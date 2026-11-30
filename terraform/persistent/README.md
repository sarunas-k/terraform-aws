# Persistent infrastructure root module
Always deployed resources:
- Route 53 zone and secondary record
- TLS certificates
- Container registry
- Failover page in S3 bucket
- Lambda function to control primary infrastructure deployments


## Structure

```
.
├── dns.tf
├── ecr.tf
├── failover-site.tf
├── github-oidc.tf
├── infra-control.tf # Lambda function "infra-control"
├── content/
│   └── lambda-infra-control/ # Lambda function source for docker image
├── templates/
│   └── failover/ # HTML
└── modules/
    ├── elastic-container-registry/
    └── static-website/
```

## Output variables

| Variable | Usage |
|---|---|
| name_servers | to be set in domain provider |
| github_actions_plan_role_arn | GH secret `AWS_TF_PLAN_ROLE_ARN` |
| github_actions_apply_role_arn | GH secret `AWS_TF_APPLY_ROLE_ARN` |
| infra_control_url | to be set in `infra/terraform.tfvars` |

## Deploment steps

Backend is "dns/terraform.tfstate" in S3 bucket.

```sh
terraform init
terraform plan
terraform apply
```
