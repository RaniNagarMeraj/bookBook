var updateBtns = document.getElementsByClassName("update-cart");

for (let i = 0; i < updateBtns.length; i++) {
  updateBtns[i].addEventListener("click", function () {
    var productId = this.dataset.product;
    var action = this.dataset.action;

    if (user == "AnonymousUser") {
      addCookieItem(productId, action, this);
    } else {
      updateUserOrder(productId, action, this);
    }
  });
}

function updateUserOrder(productId, action, btn) {
  var url = "/update_item/";

  fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken,
    },

    body: JSON.stringify({ productId: productId, action: action }),
  })
    .then((response) => response.json())
    .then((data) => {
      // Update navbar cart number
      document.getElementById("cart-total").textContent = data.cartItems;

      // Update cart page dynamically
      updateCartRow(btn, action, data);
    });
}

function updateCartRow(btn, action, data) {
  let row = btn.closest(".cart-row");
  let quantityEl = row.querySelector(".quantity");
  let price = parseFloat(
    row.querySelector("div[style*='flex:1'] p").textContent.replace("$", "")
  );
  let totalEl = row.querySelector("div[style*='flex:1']:last-child p");

  let quantity = parseInt(quantityEl.textContent);

  if (action === "add") {
    quantity += 1;
  } else if (action === "remove") {
    quantity -= 1;
  }

  if (quantity <= 0) {
    row.remove();
  } else {
    quantityEl.textContent = quantity;
    totalEl.textContent = "$" + (price * quantity).toFixed(2);
  }

  // Update cart totals at top
  document.querySelector("th h5 strong").textContent = data.cartItems;
  document.querySelector("th:nth-child(2) h5 strong").textContent =
    "$" + parseFloat(data.cartTotal).toFixed(2);
}

// For anonymous users
function addCookieItem(productId, action, btn) {
  if (action == "add") {
    if (cart[productId] == undefined) {
      cart[productId] = { quantity: 1 };
    } else {
      cart[productId]["quantity"] += 1;
    }
  }

  if (action == "remove") {
    cart[productId]["quantity"] -= 1;
    if (cart[productId]["quantity"] <= 0) {
      delete cart[productId];
    }
  }

  document.cookie = "cart=" + JSON.stringify(cart) + ";domain=;path=/";
  location.reload(); // Optional: you can enhance this to be dynamic too
}
