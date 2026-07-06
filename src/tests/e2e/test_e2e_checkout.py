"""End-to-end checkout flow for TTACart."""

import pytest

from config.credentials import credentials
from utils.data_generator import DataGenerator
from utils.logger import create_logger
from utils.visual_step import reset_step_counter, visual_step

log = create_logger("e2e-checkout")

FIRST_ITEM_ID = "test-allthethings-tshirt-red"


@pytest.mark.ui
@pytest.mark.p0
@pytest.mark.e2e
class TestCheckout:
  @pytest.fixture(autouse=True)
  def _login(self, login_page) -> None:
    log.info(f"Step 1: logging in as {credentials['standard_user']}")
    login_page.open()
    login_page.login_as(credentials["standard_user"], credentials["password"])

  def test_should_complete_checkout_successfully(
    self,
    page,
    inventory_page,
    cart_page,
    checkout_step_one_page,
    checkout_step_two_page,
    checkout_complete_page,
    request,
  ) -> None:
    test_id = request.node.nodeid
    reset_step_counter(test_id)
    customer = DataGenerator.checkout_customer()

    def step_inventory() -> None:
      log.info("Step 2: verifying the inventory page after login")
      inventory_page.assert_loaded()

    visual_step(page, "Go to the inventory page", step_inventory, test_id)

    def step_add_item() -> None:
      log.info(f'Step 3: adding item "{FIRST_ITEM_ID}" to the cart')
      inventory_page.add_to_cart(FIRST_ITEM_ID)

    visual_step(page, "Add one item to the cart", step_add_item, test_id)

    def step_open_cart() -> None:
      log.info("Step 4: opening the cart and verifying one row")
      cart_page.open()
      assert cart_page.row_count() == 1

    visual_step(page, "Open the cart", step_open_cart, test_id)

    def step_checkout_one() -> None:
      log.info(f"Step 5a: filling guest details for {customer.firstName} {customer.lastName}")
      cart_page.checkout()
      checkout_step_one_page.assert_loaded()
      checkout_step_one_page.fill_guest(customer)
      checkout_step_one_page.continue_checkout()

    visual_step(page, "Fill guest details (checkout step one)", step_checkout_one, test_id)

    def step_checkout_two() -> None:
      log.info("Step 5b: reviewing the overview and finishing the order")
      checkout_step_two_page.assert_loaded()
      checkout_step_two_page.finish()

    visual_step(page, "Finish the order (checkout step two)", step_checkout_two, test_id)

    def step_complete() -> None:
      log.info("Step 6: asserting the order is complete")
      checkout_complete_page.assert_order_complete()

    visual_step(page, "Order is complete", step_complete, test_id)
