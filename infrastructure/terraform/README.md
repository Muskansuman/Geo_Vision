# GCP infrastructure

Requires Terraform >=1.5, Google provider credentials (ADC), and permissions to create Storage, Pub/Sub and BigQuery resources.

```bash
cp terraform.tfvars.example terraform.tfvars
# edit project_id
gcloud auth application-default login
terraform init
terraform plan
terraform apply
```

Creates private raw/processed buckets, a GCS object-finalize notification to the asset-arrival topic, a retrying subscription with dead-letter topic, and a BigQuery dataset. It does not deploy Cloud Run or Dataflow workers. Review naming, region, lifecycle, retention and IAM policy before applying. Cloud resources may incur charges.
