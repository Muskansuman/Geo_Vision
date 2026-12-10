
"""Optional Google Cloud adapters. Install with `pip install -e '.[gcp]'`."""
import json, os
from pathlib import Path

class GCSStorage:
    def __init__(self, bucket_name=None):
        try:
            from google.cloud import storage
        except ImportError as e:
            raise RuntimeError("Install GeoVision GCP extras: pip install -e '.[gcp]'") from e
        self.client = storage.Client()
        self.bucket_name = bucket_name or os.environ["GEOVISION_GCS_BUCKET"]
        self.bucket = self.client.bucket(self.bucket_name)

    def upload_file(self, local_path, object_name, content_type="image/tiff"):
        blob = self.bucket.blob(object_name)
        blob.upload_from_filename(str(local_path), content_type=content_type)
        return {"uri": f"gs://{self.bucket_name}/{object_name}", "generation": blob.generation,
                "size": blob.size, "content_type": blob.content_type}

    def download_file(self, object_name, destination):
        self.bucket.blob(object_name).download_to_filename(str(destination))
        return str(destination)

class PubSubEvents:
    def __init__(self, topic_id=None, subscription_id=None, project_id=None):
        try:
            from google.cloud import pubsub_v1
        except ImportError as e:
            raise RuntimeError("Install GeoVision GCP extras: pip install -e '.[gcp]'") from e
        self.project_id = project_id or os.environ["GOOGLE_CLOUD_PROJECT"]
        self.publisher = pubsub_v1.PublisherClient()
        self.subscriber = pubsub_v1.SubscriberClient()
        self.topic_path = self.publisher.topic_path(self.project_id, topic_id or os.environ["GEOVISION_PUBSUB_TOPIC"])
        self.subscription_path = (self.subscriber.subscription_path(self.project_id, subscription_id)
                                  if subscription_id else None)

    def publish_asset_event(self, asset_id, gcs_uri, attributes=None):
        payload = json.dumps({"event_type":"ASSET_ARRIVED","asset_id":asset_id,"gcs_uri":gcs_uri}).encode()
        future = self.publisher.publish(self.topic_path, payload, **(attributes or {}))
        return {"message_id": future.result(), "topic": self.topic_path}

class BigQueryWarehouse:
    def __init__(self, dataset_id=None, project_id=None):
        try:
            from google.cloud import bigquery
        except ImportError as e:
            raise RuntimeError("Install GeoVision GCP extras: pip install -e '.[gcp]'") from e
        self.client = bigquery.Client(project=project_id)
        self.dataset_id = dataset_id or os.environ["GEOVISION_BQ_DATASET"]
        self.dataset = f"{self.client.project}.{self.dataset_id}"

    def insert_json(self, table, rows):
        errors = self.client.insert_rows_json(f"{self.dataset}.{table}", rows)
        if errors: raise RuntimeError(f"BigQuery insert errors: {errors}")
        return {"inserted":len(rows),"table":table}

    def query(self, sql, max_results=1000):
        job = self.client.query(sql)
        return [dict(row.items()) for row in job.result(max_results=max_results)]
