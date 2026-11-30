resource "aws_dynamodb_table" "products" {
  name         = "${local.name_prefix}-products"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "productId"

  attribute {
    name = "productId"
    type = "S"
  }

  tags = local.common_tags
}


resource "aws_dynamodb_table" "cart" {
  name         = "${local.name_prefix}-cart"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "userId"
  range_key    = "productId"

  attribute {
    name = "userId"
    type = "S"
  }

  attribute {
    name = "productId"
    type = "S"
  }

  tags = local.common_tags
}


resource "aws_dynamodb_table" "orders" {
  name         = "${local.name_prefix}-orders"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "orderId"

  attribute {
    name = "orderId"
    type = "S"
  }

  # Attribute used by the Global Secondary Index
  attribute {
    name = "userId"
    type = "S"
  }

  global_secondary_index {
    name            = "userId-index"
    hash_key        = "userId"
    projection_type = "ALL"
  }

  tags = local.common_tags
}


# ---------------------------------------------------------
# Sample Product 1
# ---------------------------------------------------------

resource "aws_dynamodb_table_item" "product_1" {
  table_name = aws_dynamodb_table.products.name
  hash_key   = aws_dynamodb_table.products.hash_key

  item = jsonencode({
    productId = {
      S = "P1001"
    }

    name = {
      S = "Wireless Headphones"
    }

    price = {
      N = "1499"
    }

    category = {
      S = "Electronics"
    }

    stock = {
      N = "25"
    }

    imageUrl = {
      S = "https://placehold.co/600x400?text=Headphones"
    }
  })
}


# ---------------------------------------------------------
# Sample Product 2
# ---------------------------------------------------------

resource "aws_dynamodb_table_item" "product_2" {
  table_name = aws_dynamodb_table.products.name
  hash_key   = aws_dynamodb_table.products.hash_key

  item = jsonencode({
    productId = {
      S = "P1002"
    }

    name = {
      S = "Mechanical Keyboard"
    }

    price = {
      N = "2499"
    }

    category = {
      S = "Electronics"
    }

    stock = {
      N = "15"
    }

    imageUrl = {
      S = "https://placehold.co/600x400?text=Keyboard"
    }
  })
}


# ---------------------------------------------------------
# Sample Product 3
# ---------------------------------------------------------

resource "aws_dynamodb_table_item" "product_3" {
  table_name = aws_dynamodb_table.products.name
  hash_key   = aws_dynamodb_table.products.hash_key

  item = jsonencode({
    productId = {
      S = "P1003"
    }

    name = {
      S = "Smart Watch"
    }

    price = {
      N = "3299"
    }

    category = {
      S = "Wearables"
    }

    stock = {
      N = "12"
    }

    imageUrl = {
      S = "https://placehold.co/600x400?text=Smart+Watch"
    }
  })
}