resource "aws_sqs_queue" "order_dlq" {
  name = "${local.name_prefix}-order-dlq"

  tags = local.common_tags
}


resource "aws_sqs_queue" "order_queue" {
  name                       = "${local.name_prefix}-order-queue"
  visibility_timeout_seconds = 60

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.order_dlq.arn
    maxReceiveCount     = 3
  })

  tags = local.common_tags
}