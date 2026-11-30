# On-demand primary infrastructure root module
Created/shut-down on demand:
- VPC with VPC endpoints
- Route 53 primary DNS record
- Application Load Balancer
- Auto Scaling group of EC2 instances running the app containers

## Directory structure

```
.
├── main.tf
├── ecr.tf
└── modules/
    ├── application-load-balancer/
    ├── auto-scaling-group/
    ├── route-53/
    └── vpc/
```

## Variables to be set from persistent Terraform root

| Variable | Value |
|---|---|
| `ecr_repository_name` | name of the app ECR repo |
| `certificate_arn` | Amazon Resource Name of the ALB certificate |
| `dns_zone_name` | public DNS zone name |
| `asg_image_tag_parameter_name` | SSM param where app image tag is stored |
| `infra_control_url` | "infra-control" Lambda function URL |

## Deployment steps

Backend is "infra/terraform.tfstate" in S3 bucket.

```sh
terraform init
terraform plan
terraform apply
```
