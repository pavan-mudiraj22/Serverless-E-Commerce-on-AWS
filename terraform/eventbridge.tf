resource "aws_cloudwatch_event_bus" "shopnova" {
  name = "${local.name_prefix}-event-bus"

  tags = local.common_tags
}

resource "aws_cloudwatch_event_rule" "order_processed" {
  name           = "${local.name_prefix}-order-processed"
  event_bus_name = aws_cloudwatch_event_bus.shopnova.name
  event_pattern = jsonencode({
    source      = ["shopnova.orders"]
    detail-type = ["OrderProcessed"]
  })
}

resource "aws_cloudwatch_event_target" "order_event_logger" {
  rule           = aws_cloudwatch_event_rule.order_processed.name
  event_bus_name = aws_cloudwatch_event_bus.shopnova.name
  target_id      = "OrderEventLogger"
  arn            = aws_lambda_function.event_logger.arn
}

resource "aws_lambda_permission" "eventbridge" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.event_logger.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.order_processed.arn
}
