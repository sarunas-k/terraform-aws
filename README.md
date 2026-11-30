# Portfolio project - AWS infrastructure managed by Terraform
Page to show visual diagram of the infrastructure. Primary app runs on EC2 instances behind load balancer, secondary (failover) is served from CloudFront.

## Content

- Primary environment (primary DNS record) points to application load balancer. Secondary environment (failover DNS record) points to the page on CloudFront.
- Primary environment is shut off by default to save cost on my AWS account. Anyone can start it temporarily on demand.
- Deploy/Shut-down buttons on webpage UI call "infra-control" Lambda which in turn start the GitHub Actions pipelines.

## Directory structure

```
.
├── .github/workflows/
├── src/ # Source of primary application
└── terraform/
    ├── bootstrap/ # tf root: bucket which stores state
    ├── infra/ # tf root: primary separate root to create/shutoff on-demand
    └── persistent/ # tf root: always deployed resources
```

## GH Actions pipelines

| Workflow | Trigger |
|---|---|
| terraform-plan | PR on `terraform/infra/**` |
| terraform-apply | push to main branch on `terraform/infra/**` or manual dispatch |
| terraform-destroy | manual dispatch with input or by API |

## Deployment steps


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

7. Set Lambda function URL. Use output of Terraform "infra_control_url" from persistent root to fill "infra_control_url" variable in on-demand root `terraform/infra/terraform.tfvars`.

8. Build and push primary app image

   ```sh
   src/build-and-push.sh
   ```

## Update docker image for primary app

Run the script again. Initiate ASG rollout restart or redeploy.

The SSM parameter `/app/image-tag` belongs to `infra/`, so the daily destroy deletes it and the next
deploy recreates it from `asg_image_tag_initial`. Changing only the SSM value is lost at the next
destroy. Creating the parameter by hand while `infra/` is down makes the next deploy fail with
`ParameterAlreadyExists`.

## Future improvements

- Run the app on EKS behind the ALB with the Auto Scaling group managing the EKS nodes instead of application instances
- Build and deploy the app image and the failover page through CI/CD
