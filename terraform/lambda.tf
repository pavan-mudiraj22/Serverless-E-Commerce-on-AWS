# =========================================================
# LAMBDA ZIP PACKAGES
# =========================================================

data "archive_file" "products" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/products"
  output_path = "${path.module}/.build/products.zip"
}

data "archive_file" "cart" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/cart"
  output_path = "${path.module}/.build/cart.zip"
}

data "archive_file" "orders" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/orders"
  output_path = "${path.module}/.build/orders.zip"
}

data "archive_file" "order_worker" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/order_worker"
  output_path = "${path.module}/.build/order_worker.zip"
}

data "archive_file" "event_logger" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/event_logger"
  output_path = "${path.module}/.build/event_logger.zip"
}


# =========================================================
# PRODUCTS LAMBDA
# =========================================================

resource "aws_lambda_function" "products" {
  function_name = "${local.name_prefix}-products"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"

  filename         = data.archive_file.products.output_path
  source_code_hash = data.archive_file.products.output_base64sha256

  timeout = 10

  environment {
    variables = {
      PRODUCTS_TABLE = aws_dynamodb_table.products.name
    }
  }

  tags = local.common_tags
}


# =========================================================
# CART LAMBDA
# =========================================================

resource "aws_lambda_function" "cart" {
  function_name = "${local.name_prefix}-cart"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"

  filename         = data.archive_file.cart.output_path
  source_code_hash = data.archive_file.cart.output_base64sha256

  timeout = 10

  environment {
    variables = {
      CART_TABLE = aws_dynamodb_table.cart.name
    }
  }

  tags = local.common_tags
}


# =========================================================
# ORDERS LAMBDA
# =========================================================

resource "aws_lambda_function" "orders" {
  function_name = "${local.name_prefix}-orders"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"

  filename         = data.archive_file.orders.output_path
  source_code_hash = data.archive_file.orders.output_base64sha256

  timeout = 10

  environment {
    variables = {
      ORDERS_TABLE    = aws_dynamodb_table.orders.name
      ORDER_QUEUE_URL = aws_sqs_queue.order_queue.url
    }
  }

  tags = local.common_tags
}


# =========================================================
# ORDER WORKER LAMBDA
# =========================================================

resource "aws_lambda_function" "order_worker" {
  function_name = "${local.name_prefix}-order-worker"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"

  filename         = data.archive_file.order_worker.output_path
  source_code_hash = data.archive_file.order_worker.output_base64sha256

  timeout = 30

  environment {
    variables = {
      ORDERS_TABLE = aws_dynamodb_table.orders.name
      EVENT_BUS    = aws_cloudwatch_event_bus.shopnova.name
    }
  }

  tags = local.common_tags
}


# =========================================================
# EVENT LOGGER LAMBDA
# =========================================================

resource "aws_lambda_function" "event_logger" {
  function_name = "${local.name_prefix}-event-logger"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"

  filename         = data.archive_file.event_logger.output_path
  source_code_hash = data.archive_file.event_logger.output_base64sha256

  timeout = 10

  tags = local.common_tags
}


# =========================================================
# SQS → ORDER WORKER
# =========================================================

resource "aws_lambda_event_source_mapping" "order_worker" {
  event_source_arn = aws_sqs_queue.order_queue.arn
  function_name    = aws_lambda_function.order_worker.arn

  batch_size = 1
  enabled    = true
}