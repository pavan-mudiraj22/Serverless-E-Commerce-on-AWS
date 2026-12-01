resource "aws_apigatewayv2_api" "http" {
  name          = "${local.name_prefix}-api"
  protocol_type = "HTTP"

  cors_configuration {
    allow_origins = ["*"]

    allow_methods = [
      "GET",
      "POST",
      "PUT",
      "DELETE",
      "OPTIONS"
    ]

    allow_headers = [
      "content-type"
    ]
  }

  tags = local.common_tags
}


resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.http.id
  name        = "$default"
  auto_deploy = true

  tags = local.common_tags
}


# =========================================================
# PRODUCTS
# =========================================================

resource "aws_apigatewayv2_integration" "products" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.products.invoke_arn
  payload_format_version = "2.0"
}


resource "aws_apigatewayv2_route" "products" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /products"
  target    = "integrations/${aws_apigatewayv2_integration.products.id}"
}


resource "aws_apigatewayv2_route" "product" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /products/{productId}"
  target    = "integrations/${aws_apigatewayv2_integration.products.id}"
}


# =========================================================
# CART
# =========================================================

resource "aws_apigatewayv2_integration" "cart" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.cart.invoke_arn
  payload_format_version = "2.0"
}


# POST /cart
# Add item to cart

resource "aws_apigatewayv2_route" "cart_post" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /cart"
  target    = "integrations/${aws_apigatewayv2_integration.cart.id}"
}


# GET /cart/{userId}
# Get user's cart

resource "aws_apigatewayv2_route" "cart_get" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /cart/{userId}"
  target    = "integrations/${aws_apigatewayv2_integration.cart.id}"
}


# PUT /cart/{userId}/{productId}
# Update quantity

resource "aws_apigatewayv2_route" "cart_put" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "PUT /cart/{userId}/{productId}"
  target    = "integrations/${aws_apigatewayv2_integration.cart.id}"
}


# DELETE /cart/{userId}/{productId}
# Remove one product

resource "aws_apigatewayv2_route" "cart_delete_item" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "DELETE /cart/{userId}/{productId}"
  target    = "integrations/${aws_apigatewayv2_integration.cart.id}"
}


# DELETE /cart/{userId}
# Clear entire cart

resource "aws_apigatewayv2_route" "cart_delete_all" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "DELETE /cart/{userId}"
  target    = "integrations/${aws_apigatewayv2_integration.cart.id}"
}


# =========================================================
# ORDERS
# =========================================================

resource "aws_apigatewayv2_integration" "orders" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.orders.invoke_arn
  payload_format_version = "2.0"
}


# POST /orders
# Create order

resource "aws_apigatewayv2_route" "orders_post" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /orders"
  target    = "integrations/${aws_apigatewayv2_integration.orders.id}"
}


# GET /orders/{userId}
# Get user's orders

resource "aws_apigatewayv2_route" "orders_get" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /orders/{userId}"
  target    = "integrations/${aws_apigatewayv2_integration.orders.id}"
}


# =========================================================
# LAMBDA PERMISSIONS
# =========================================================

resource "aws_lambda_permission" "api_products" {
  statement_id  = "AllowAPIGatewayProducts"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.products.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}


resource "aws_lambda_permission" "api_cart" {
  statement_id  = "AllowAPIGatewayCart"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.cart.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}


resource "aws_lambda_permission" "api_orders" {
  statement_id  = "AllowAPIGatewayOrders"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.orders.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}