# Highly available service on AWS with Terraform
Primary traffic goes to EC2 instances behind an Application Load Balancer with Route 53 failover to a static CloudFront page. The primary environment is off by default to keep costs low. It can be started and shut down from the web UI with a passcode. Buttons call "infra-control" Lambda which triggers GitHub Actions pipelines.

![Deploy flow: you press the Deploy button on the failover page, AWS Lambda starts GitHub Actions, which creates the EC2 servers that run the website](terraform/deploy-flow.svg)\
*Overview*

![Architecture diagram: Route 53 fails over from the ALB and EC2 Auto Scaling group to a CloudFront page backed by S3](terraform/architecture.png)\
*Architecture*

## Goals

Portfolio project built for hands on practice and to showcase my skills in:

- Infrastructure as code with Terraform
- GitHub Actions CI/CD with authentication to AWS through OIDC
- DNS failover between load-balanced application and a static page
- Cost control with shutdown by default primary environment and daily auto-shutdown

## AWS services used

| Category | Services |
|---|---|
| Compute and networking | EC2 Auto Scaling, Application Load Balancer, VPC with endpoints, CloudFront, Route 53 |
| Automation | Lambda, EventBridge Scheduler, ECR |
| Security | IAM with GitHub OIDC, Secrets Manager, ACM |
| Storage and operations | S3, SSM Parameter Store, CloudWatch Logs |

## How it works

### Directory structure

```
.
├── .github/workflows/
├── src/ # Source of primary application
└── terraform/
    ├── bootstrap/   # Remote state bucket
    ├── persistent/  # Long lived resources
    └── infra/       # On-demand primary environment
```

The configuration is split into separate Terraform states so the primary environment can be created and destroyed without touching the long lived resources.

### GH Actions pipelines

| Workflow | Trigger |
|---|---|
| terraform-plan | PR on `terraform/infra/**` |
| terraform-apply | push to main branch on `terraform/infra/**` or manual dispatch |
| terraform-destroy | manual dispatch with input or by API |

## Deployment


1. Create remote state bucket and state roles

   ```sh
   cd terraform/bootstrap
   terraform apply
   ```

2. Create ECR repository for Lambda so the Lambda function docker image can be pushed

   ```sh
   cd terraform/persistent
   terraform apply -target=module.infra_control_ecr
   ```

3. Build and push Lambda image

   ```sh
   terraform/persistent/content/lambda-infra-control/build-and-push.sh
   ```

4. Create all persistent infrastructure

   ```sh
   cd terraform/persistent
   terraform apply
   ```

5. Create AWS Secrets Manager secret value for Lambda > GitHub connection.

      | Secret ID | Value (json string) |
      |---|---|
      | infra-control | {"github_token": "<GITHUB_TOKEN>", "passcode": "<PASSCODE>"} |

6. Set GH repository secrets
      | Name | Value |
      |---|---|
      | AWS_TF_PLAN_ROLE_ARN | Amazon Resource Name of role for GH Actions terraform plan (terraform output var "github_actions_plan_role_arn") |
      | AWS_TF_APPLY_ROLE_ARN | Amazon Resource Name of role for GH Actions terraform apply (terraform output var "github_actions_apply_role_arn") |

7. Set Lambda function URL. Use output of Terraform "infra_control_url" from `terraform/persistent` to fill "infra_control_url" variable in `terraform/infra/terraform.tfvars`.

8. Build and push primary app image

   ```sh
   src/build-and-push.sh
   ```

### Update docker image for primary app

Run the script again. Initiate ASG rollout restart or redeploy.

```sh
src/build-and-push.sh
```

## Future improvements

- Run the app on EKS behind the ALB with the Auto Scaling group managing the EKS nodes instead of application instances
- Build and deploy the app image and the failover page through CI/CD
