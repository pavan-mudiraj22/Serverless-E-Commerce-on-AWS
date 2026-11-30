resource "aws_sqs_queue" "order_queue" {
  name                       = "${local.name_prefix}-order-queue"
  visibility_timeout_seconds = 60

  tags = local.common_tags
}
