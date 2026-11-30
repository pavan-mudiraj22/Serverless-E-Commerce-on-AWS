output "api_url" {
  value = aws_apigatewayv2_api.http.api_endpoint
}

output "frontend_website_url" {
  value = aws_s3_bucket_website_configuration.frontend.website_endpoint
}

output "frontend_bucket" {
  value = aws_s3_bucket.frontend.bucket
}

output "products_table" {
  value = aws_dynamodb_table.products.name
}

output "cart_table" {
  value = aws_dynamodb_table.cart.name
}

output "orders_table" {
  value = aws_dynamodb_table.orders.name
}

output "order_queue_url" {
  value = aws_sqs_queue.order_queue.url
}
