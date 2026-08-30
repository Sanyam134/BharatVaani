terraform {
  required_version = ">= 1.5.0"

  required_providers {
    kind = {
      source  = "tehcyx/kind"
      version = "~> 0.9"
    }
  }
}

provider "kind" {}

module "kind_cluster" {
  source = "../../modules/kind"

  cluster_name = "bharatvaani-dev"
  node_image   = "kindest/node:v1.35.0"
}
