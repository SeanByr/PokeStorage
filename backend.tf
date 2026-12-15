terraform {
  # Store Terraform state within our private S3 bucket
  backend "s3" {
    key    = "pokestorage/terraform.tfstate"
    region = "us-east-1"

    # Encrypt the stored state file
    encrypt = true

    # Prevent simultaneous updates to Terraform state
    use_lockfile = true
  }
}
