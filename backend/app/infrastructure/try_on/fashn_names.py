"""What FASHN's models call our categories. Shared by their API and open model."""

from app.domain.models import Category

CATEGORY_NAMES = {
    Category.TOP: "tops",
    Category.BOTTOM: "bottoms",
    Category.ONE_PIECE: "one-pieces",
}
