
terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = { source = "hashicorp/google", version = ">= 5.20" }
  }
}
data "google_project" "current" {}
resource "google_project_service" "required" {
  for_each = toset(["storage.googleapis.com","pubsub.googleapis.com","bigquery.googleapis.com","dataflow.googleapis.com"])
  project = var.project_id
  service = each.value
  disable_on_destroy = false
}
provider "google" {
  project = var.project_id
  region  = var.region
}
variable "project_id" { type = string }
variable "region" { type = string, default = "asia-south1" }
variable "name_prefix" { type = string, default = "geovision" }
variable "bucket_location" { type = string, default = "ASIA" }
resource "google_storage_bucket" "raw" {
  name                        = "${var.project_id}-${var.name_prefix}-raw"
  location                    = var.bucket_location
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  versioning { enabled = true }
  lifecycle_rule {
    condition { age = 30 }
    action { type = "SetStorageClass", storage_class = "NEARLINE" }
  }
}
resource "google_storage_bucket" "processed" {
  name                        = "${var.project_id}-${var.name_prefix}-processed"
  location                    = var.bucket_location
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
}
resource "google_pubsub_topic" "asset_arrived" {
  name = "${var.name_prefix}-asset-arrived"
}
resource "google_pubsub_topic" "dead_letter" {
  name = "${var.name_prefix}-dead-letter"
}
resource "google_pubsub_subscription" "processor" {
  name                       = "${var.name_prefix}-processor"
  topic                      = google_pubsub_topic.asset_arrived.id
  ack_deadline_seconds       = 60
  message_retention_duration = "604800s"
  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }
  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.dead_letter.id
    max_delivery_attempts = 5
  }
}
resource "google_bigquery_dataset" "warehouse" {
  dataset_id                 = replace("${var.name_prefix}_warehouse", "-", "_")
  location                   = var.bucket_location
  delete_contents_on_destroy = false
}
output "raw_bucket" { value = google_storage_bucket.raw.name }
output "processed_bucket" { value = google_storage_bucket.processed.name }
output "pubsub_topic" { value = google_pubsub_topic.asset_arrived.name }
output "bigquery_dataset" { value = google_bigquery_dataset.warehouse.dataset_id }

resource "google_pubsub_topic_iam_member" "gcs_publisher" {
  topic  = google_pubsub_topic.asset_arrived.name
  role   = "roles/pubsub.publisher"
  member = "serviceAccount:service-${data.google_project.current.number}@gs-project-accounts.iam.gserviceaccount.com"
}
resource "google_storage_notification" "raw_object_finalize" {
  bucket         = google_storage_bucket.raw.name
  payload_format = "JSON_API_V1"
  topic          = google_pubsub_topic.asset_arrived.id
  event_types    = ["OBJECT_FINALIZE"]
  depends_on     = [google_pubsub_topic_iam_member.gcs_publisher]
}
