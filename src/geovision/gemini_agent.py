
"""Gemini investigation assistant with allowlisted, read-only BigQuery tools.

Requires `pip install -e '.[genai,gcp]'` and GEMINI_API_KEY or Vertex AI setup.
The model cannot submit arbitrary SQL: it may call only the functions below.
"""
import json, os
from .cloud import BigQueryWarehouse

def _tool_failure_summary(warehouse, days=7):
    days=max(1,min(int(days),90))
    sql=f"""SELECT rule_id, COUNT(*) AS failures
      FROM `{warehouse.dataset}.fact_quality_checks`
      WHERE status='FAIL' AND checked_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
      GROUP BY rule_id ORDER BY failures DESC LIMIT 20"""
    return warehouse.query(sql)

def _tool_provider_quality(warehouse, days=30):
    days=max(1,min(int(days),365))
    sql=f"""SELECT provider, COUNTIF(status='FAIL') AS failures,
      COUNT(*) AS checks, SAFE_DIVIDE(COUNTIF(status='FAIL'),COUNT(*)) AS failure_rate
      FROM `{warehouse.dataset}.fact_quality_checks`
      WHERE checked_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)
      GROUP BY provider ORDER BY failure_rate DESC LIMIT 50"""
    return warehouse.query(sql)

def _tool_recent_runs(warehouse, limit=10):
    limit=max(1,min(int(limit),50))
    sql=f"""SELECT run_id, status, asset_count, success_count, failure_count, duration_seconds, started_at
      FROM `{warehouse.dataset}.fact_asset_processing`
      ORDER BY started_at DESC LIMIT {limit}"""
    return warehouse.query(sql)

def ask_gemini(question, warehouse=None, model=None):
    try:
        from google import genai
        from google.genai import types
    except ImportError as e:
        raise RuntimeError("Install Gemini extra: pip install -e '.[genai]'") from e
    client=genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    warehouse=warehouse or BigQueryWarehouse()
    funcs={
      "get_quality_failures":lambda days=7:_tool_failure_summary(warehouse,days),
      "get_provider_quality":lambda days=30:_tool_provider_quality(warehouse,days),
      "get_recent_pipeline_runs":lambda limit=10:_tool_recent_runs(warehouse,limit)
    }
    declarations=[
      types.FunctionDeclaration(name="get_quality_failures",description="Get quality failure counts grouped by rule for a recent time window.",parameters=types.Schema(type="OBJECT",properties={"days":types.Schema(type="INTEGER",description="Lookback days, 1 to 90") })),
      types.FunctionDeclaration(name="get_provider_quality",description="Compare quality failure rates by provider.",parameters=types.Schema(type="OBJECT",properties={"days":types.Schema(type="INTEGER",description="Lookback days, 1 to 365")})),
      types.FunctionDeclaration(name="get_recent_pipeline_runs",description="Get recent pipeline run outcomes.",parameters=types.Schema(type="OBJECT",properties={"limit":types.Schema(type="INTEGER",description="Maximum rows, 1 to 50")})),
    ]
    config=types.GenerateContentConfig(
      system_instruction=("You are GeoVision's imagery operations investigator. Use only the supplied read-only tools. "
      "Never invent metrics. Explain which query evidence supports each conclusion. Distinguish correlation from root cause. "
      "If evidence is insufficient, say so. Never request credentials or execute writes."),
      tools=[types.Tool(function_declarations=declarations)], temperature=0.1)
    response=client.models.generate_content(model=model or os.getenv("GEMINI_MODEL","gemini-2.0-flash"),
                                            contents=question,config=config)
    evidence=[]
    # Process one function-call round; return evidence explicitly for audit.
    for part in (response.candidates[0].content.parts if response.candidates else []):
        call=getattr(part,"function_call",None)
        if call and call.name in funcs:
            args=dict(call.args or {})
            result=funcs[call.name](**args)
            evidence.append({"tool":call.name,"arguments":args,"rows":result})
    if evidence:
        follow=client.models.generate_content(
          model=model or os.getenv("GEMINI_MODEL","gemini-2.0-flash"),
          contents=[question, "Evidence returned by approved read-only tools:\n"+json.dumps(evidence,default=str)],
          config=types.GenerateContentConfig(system_instruction=config.system_instruction,temperature=0.1))
        answer=follow.text or response.text or "No response generated."
    else:
        answer=response.text or "No answer generated; the model did not request an approved evidence tool."
    return {"answer":answer,"evidence":evidence,"model":model or os.getenv("GEMINI_MODEL","gemini-2.0-flash"),
            "safety":"Read-only allowlisted BigQuery tools; arbitrary SQL and write operations are not exposed."}
