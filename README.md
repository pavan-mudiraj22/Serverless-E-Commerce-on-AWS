# 🛒 ShopNova — Serverless E-Commerce on AWS

ShopNova is a **serverless e-commerce application built on AWS**, with infrastructure provisioned using **Terraform** and deployment automated using **GitHub Actions**.

The application provides product browsing, shopping cart management, order placement, and order tracking using AWS managed and serverless services.

---

## 🏗️ Architecture

```text
                         ┌───────────────┐
                         │     User      │
                         │ Web Browser   │
                         └───────┬───────┘
                                 │
                                 ▼
                         ┌───────────────┐
                         │   Amazon S3   │
                         │   Frontend    │
                         └───────┬───────┘
                                 │
                                 ▼
                         ┌───────────────┐
                         │ API Gateway   │
                         │   HTTP API    │
                         └───────┬───────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
              ▼                  ▼                  ▼
        ┌───────────┐      ┌───────────┐      ┌───────────┐
        │ Products  │      │   Cart    │      │  Orders   │
        │  Lambda   │      │  Lambda   │      │  Lambda   │
        └─────┬─────┘      └─────┬─────┘      └─────┬─────┘
              │                  │                  │
              ▼                  ▼                  ▼
        ┌───────────┐      ┌───────────┐      ┌───────────┐
        │ DynamoDB  │      │ DynamoDB  │      │ DynamoDB  │
        │ Products  │      │   Cart    │      │  Orders   │
        └───────────┘      └───────────┘      └─────┬─────┘
                                                    │
                                                    ▼
                                             ┌─────────────┐
                                             │     SQS     │
                                             │ Order Queue │
                                             └──────┬──────┘
                                                    │
                                                    ▼
                                             ┌─────────────┐
                                             │    Order     │
                                             │    Worker    │
                                             │    Lambda    │
                                             └─────────────┘

                         ┌──────────────────────┐
                         │     EventBridge      │
                         └──────────┬───────────┘
                                    │
                                    ▼
                            Event Logger Lambda

                         ┌──────────────────────┐
                         │      CloudWatch      │
                         │  Logs & Monitoring   │
                         └──────────────────────┘
```

---

# ☁️ AWS Services Used

| AWS Service            | Purpose                                |
| ---------------------- | -------------------------------------- |
| **Amazon S3**          | Hosts the static frontend              |
| **Amazon API Gateway** | Provides HTTP API endpoints            |
| **AWS Lambda**         | Runs serverless backend functions      |
| **Amazon DynamoDB**    | Stores products, cart, and order data  |
| **Amazon SQS**         | Provides asynchronous order processing |
| **Amazon EventBridge** | Handles application events             |
| **Amazon CloudWatch**  | Logging and monitoring                 |
| **AWS IAM**            | Manages permissions for AWS resources  |

---

# 🛠️ DevOps & Development Technologies

- Terraform
- GitHub Actions
- Git & GitHub
- AWS CLI
- Python
- Boto3
- HTML
- CSS
- JavaScript

---

# 🚀 Key Features

### 🛍️ Product Management

- Display products from DynamoDB
- Product name, price, category, stock and image
- Load products through API Gateway and Lambda

### 🛒 Shopping Cart

- Add products to cart
- Store cart information in DynamoDB
- Retrieve cart using User ID

### 📦 Order Management

- Place orders
- Generate unique order IDs
- Store orders in DynamoDB
- Retrieve orders using User ID
- Track order status

### ⚡ Asynchronous Processing

Orders can be sent to an Amazon SQS queue for asynchronous processing.

```text
Orders Lambda
     │
     ▼
   SQS Queue
     │
     ▼
Order Worker Lambda
```

### 🔔 Event-Driven Processing

Amazon EventBridge is used for application event processing.

```text
EventBridge
     │
     ▼
Event Logger Lambda
```

### 📊 Monitoring

AWS CloudWatch is used for Lambda logging and monitoring.

---

# 📁 Project Structure

```text
shopnova-serverless-ecommerce/
│
├── terraform/
│   ├── providers.tf
│   ├── variables.tf
│   ├── locals.tf
│   ├── iam.tf
│   ├── dynamodb.tf
│   ├── s3.tf
│   ├── sqs.tf
│   ├── eventbridge.tf
│   ├── lambda.tf
│   ├── api_gateway.tf
│   ├── cloudwatch.tf
│   ├── outputs.tf
│   └── terraform.tfvars.example
│
├── lambda/
│   ├── products/
│   │   └── lambda_function.py
│   ├── cart/
│   │   └── lambda_function.py
│   ├── orders/
│   │   └── lambda_function.py
│   ├── order_worker/
│   │   └── lambda_function.py
│   └── event_logger/
│       └── lambda_function.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js.tftpl
│
├── .github/
│   └── workflows/
│       └── deploy.yml
│
├── .gitignore
└── README.md
```

---

# 🗄️ DynamoDB Design

## Products Table

```text
Table: shopnova-dev-products

Partition Key:
productId
```

Example:

```json
{
  "productId": "P1003",
  "name": "Smart Watch",
  "price": 3299,
  "category": "Wearables",
  "stock": 12
}
```

---

## Cart Table

```text
Table: shopnova-dev-cart

Partition Key:
userId

Sort Key:
productId
```

Example:

```json
{
  "userId": "U1001",
  "productId": "P1003",
  "quantity": 1
}
```

---

## Orders Table

```text
Table: shopnova-dev-orders

Partition Key:
orderId
```

Global Secondary Index:

```text
userId-index
```

The GSI allows orders to be queried using the user's ID.

---

# 🔌 API Endpoints

## Get Products

```text
GET /products
```

Returns all available products.

---

## Add Product to Cart

```text
POST /cart
```

Request:

```json
{
  "userId": "U1001",
  "productId": "P1003",
  "quantity": 1
}
```

---

## View Cart

```text
GET /cart/{userId}
```

Example:

```text
GET /cart/U1001
```

---

## Create Order

```text
POST /orders
```

Request:

```json
{
  "userId": "U1001",
  "items": [
    {
      "productId": "P1003",
      "name": "Smart Watch",
      "quantity": 1,
      "price": 3299
    }
  ],
  "total": 3299
}
```

---

## View Orders

```text
GET /orders/{userId}
```

Example:

```text
GET /orders/U1001
```

---

# 🔐 IAM & Security

AWS IAM is used to control access between AWS services.

Lambda functions receive only the permissions required to interact with services such as:

- DynamoDB
- SQS
- EventBridge
- CloudWatch Logs

Terraform-managed IAM policies are used instead of manually configuring permissions through the AWS Console.

---

# 🏗️ Infrastructure as Code

Terraform is used to provision the AWS infrastructure.

Resources include:

- S3 bucket
- API Gateway
- Lambda functions
- DynamoDB tables
- DynamoDB GSI
- SQS queue
- EventBridge resources
- IAM roles and policies
- CloudWatch resources

---

# 🔄 CI/CD with GitHub Actions

GitHub Actions is used to automate deployment.

The workflow performs tasks such as:

```text
GitHub Repository
       │
       ▼
GitHub Actions
       │
       ├── Checkout
       ├── Configure AWS Credentials
       ├── Terraform Init
       ├── Terraform Validate
       ├── Terraform Plan
       └── Terraform Apply
```

This reduces manual deployment steps and provides a repeatable deployment process.

---

# 🧪 Testing

The application was tested end-to-end.

### Product Test

Successfully loaded products including:

- Smart Watch
- Mechanical Keyboard
- Wireless Headphones

### Cart Test

Successfully added products to a user's cart and retrieved cart data.

Example:

```json
{
  "items": [
    {
      "quantity": 1,
      "userId": "U1001",
      "productId": "P1003"
    }
  ]
}
```

### Order Test

Successfully created and retrieved orders.

Example:

```json
{
  "orderId": "ORD-A40AAFF990",
  "userId": "U1001",
  "status": "PLACED",
  "total": 3299
}
```

---

# ⚙️ Deployment

## Prerequisites

Install:

- AWS CLI
- Terraform
- Git
- Python

Configure AWS:

```bash
aws configure
```

Verify the AWS account:

```bash
aws sts get-caller-identity
```

---

## Clone Repository

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd shopnova-serverless-ecommerce
```

---

## Initialize Terraform

```bash
cd terraform
terraform init
```

---

## Format Terraform

```bash
terraform fmt
```

---

## Validate

```bash
terraform validate
```

---

## Review Changes

```bash
terraform plan
```

---

## Deploy

```bash
terraform apply
```

Confirm with:

```text
yes
```

---

## Get Frontend URL

```bash
terraform output frontend_website_url
```

---

# 🧹 Destroy Infrastructure

To remove the Terraform-managed AWS resources:

```bash
terraform destroy
```

> ⚠️ Use this command carefully because it deletes resources managed by Terraform.

---

# 🔒 Files Not to Commit

Do not push sensitive or generated Terraform files to GitHub.

```text
terraform.tfvars
terraform.tfstate
terraform.tfstate.backup
.terraform/
```

These are included in `.gitignore`.

---

# 📚 What I Learned

This project helped me gain practical experience with:

- AWS serverless architecture
- Terraform Infrastructure as Code
- AWS Lambda
- API Gateway
- DynamoDB
- DynamoDB Global Secondary Index
- Amazon SQS
- Amazon EventBridge
- CloudWatch
- IAM permissions
- S3 static website hosting
- AWS CLI
- Python and Boto3
- Git and GitHub
- GitHub Actions CI/CD
- AWS troubleshooting and debugging

---

# ⭐ Project Highlights

- ✅ Serverless AWS architecture
- ✅ Infrastructure automated using Terraform
- ✅ CI/CD using GitHub Actions
- ✅ S3 static website hosting
- ✅ API Gateway + Lambda backend
- ✅ DynamoDB data storage
- ✅ SQS asynchronous processing
- ✅ EventBridge event-driven processing
- ✅ CloudWatch monitoring
- ✅ IAM-based access control
- ✅ End-to-end e-commerce workflow
