resource "aws_cloudwatch_log_group" "products" {
  name              = "/aws/lambda/${aws_lambda_function.products.function_name}"
  retention_in_days = 7
}

resource "aws_cloudwatch_log_group" "cart" {
  name              = "/aws/lambda/${aws_lambda_function.cart.function_name}"
  retention_in_days = 7
}

resource "aws_cloudwatch_log_group" "orders" {
  name              = "/aws/lambda/${aws_lambda_function.orders.function_name}"
  retention_in_days = 7
}

resource "aws_cloudwatch_log_group" "order_worker" {
  name              = "/aws/lambda/${aws_lambda_function.order_worker.function_name}"
  retention_in_days = 7
}

resource "aws_cloudwatch_log_group" "event_logger" {
  name              = "/aws/lambda/${aws_lambda_function.event_logger.function_name}"
  retention_in_days = 7
}
