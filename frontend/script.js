
const API = "http://127.0.0.1:8000/api";

let products = [];
let cart = [];
let token = localStorage.getItem("token") || "";
let activeCategory = "all";
let isRegistering = false;
let wishlist = JSON.parse(localStorage.getItem("wishlist") || "[]");

const $ = (id) => document.getElementById(id);

function escapeHTML(value = "") {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function money(value) {
    return "$" + Number(value || 0).toFixed(2);
}

async function request(url, options = {}) {
    const headers = {
        ...(options.headers || {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {})
    };

    if (options.body) headers["Content-Type"] = "application/json";

    const response = await fetch(`${API}${url}`, {
        ...options,
        headers
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
    }

    return data;
}

/* CATEGORY NORMALIZATION */

function normalizeCategory(value = "") {
    const category = String(value)
        .toLowerCase()
        .replace(/&/g, "and")
        .replace(/[^a-z]/g, "");

    if (category.includes("electronic")) return "electronics";
    if (category.includes("fashion")) return "fashion";
    if (category.includes("accessor")) return "accessories";
    if (category.includes("homeliving") || category === "home" ||
        category.includes("living") || category.includes("decor")) {
        return "home";
    }

    return category;
}

function getProductCategory(product) {
    const category = normalizeCategory(product.category || "");

    if (["electronics", "fashion", "accessories", "home"].includes(category)) {
        return category;
    }

    const details = `${product.name || ""} ${product.description || ""}`.toLowerCase();

    if (/phone|laptop|camera|headphone|speaker|tablet|watch|charger|keyboard|mouse|electronic/.test(details)) {
        return "electronics";
    }

    if (/shirt|dress|jeans|jacket|hoodie|fashion|clothing|shoes|sneaker/.test(details)) {
        return "fashion";
    }

    if (/bag|wallet|sunglasses|jewelry|bracelet|necklace|belt|accessory/.test(details)) {
        return "accessories";
    }

    if (/lamp|chair|table|sofa|cushion|home|kitchen|decor|vase|blanket/.test(details)) {
        return "home";
    }

    return "other";
}

/* PRODUCTS */

async function loadProducts() {
    const grid = $("productGrid");

    if (grid) grid.innerHTML = '<p class="loading">Loading products...</p>';

    try {
        const result = await request("/products");

        products = Array.isArray(result)
            ? result
            : result.products || result.items || [];

        displayProducts();
    } catch (error) {
        if (grid) {
            grid.innerHTML = `<p>Unable to load products. ${escapeHTML(error.message)}</p>`;
        }
    }
}

function displayProducts() {
    const grid = $("productGrid");
    if (!grid) return;

    const search = ($("searchInput")?.value || "").trim().toLowerCase();

    const filtered = products.filter(product => {
        const category = getProductCategory(product);

        const matchesCategory =
            activeCategory === "all" || category === activeCategory;

        const searchableText = `
            ${product.name || ""}
            ${product.description || ""}
            ${product.category || ""}
        `.toLowerCase();

        const matchesSearch = searchableText.includes(search);

        return matchesCategory && matchesSearch;
    });

    if (!filtered.length) {
        grid.innerHTML = `
            <div class="empty-products">
                <h3>No products found</h3>
                <p>Is category mein abhi products available nahi hain.</p>
                <button class="add-btn" onclick="selectCategory('all')">
                    View All Products
                </button>
            </div>
        `;
        return;
    }

    grid.innerHTML = filtered.map(product => {
        const image = product.image_url || "";
        const safeImage = /^https:\/\//i.test(image)
            ? escapeHTML(image)
            : "";

        const isWishlisted = wishlist.includes(Number(product.id));

        return `
            <article class="product-card">
                <div class="product-image">
                    ${
                        safeImage
                            ? `<img src="${safeImage}"
                                alt="${escapeHTML(product.name)}"
                                onerror="this.style.display='none';this.parentElement.innerHTML='🛍️';">`
                            : "🛍️"
                    }
                </div>

                <div class="product-info">
                    <h3>${escapeHTML(product.name)}</h3>
                    <p>${escapeHTML(product.description || "Explore this product.")}</p>

                    <div class="product-bottom">
                        <span class="product-price">${money(product.price)}</span>
                        <button class="add-btn"
                            onclick="addToCart(${Number(product.id)})">
                            Add to Cart
                        </button>
                    </div>

                    <button class="text-btn"
                        onclick="toggleWishlist(${Number(product.id)})">
                        ${isWishlisted ? "♥ Saved" : "♡ Add to Wishlist"}
                    </button>
                </div>
            </article>
        `;
    }).join("");
}

/* CATEGORY FILTERS */

function selectCategory(category) {
    activeCategory = normalizeCategory(category || "all");

    if (!activeCategory || activeCategory === "other") {
        activeCategory = "all";
    }

    if ($("searchInput")) $("searchInput").value = "";

    document.querySelectorAll(".filter-btn").forEach(button => {
        const buttonCategory = normalizeCategory(button.dataset.category || "all");
        button.classList.toggle("active", buttonCategory === activeCategory);
    });

    displayProducts();

    $("products")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

document.querySelectorAll(".filter-btn").forEach(button => {
    button.addEventListener("click", () => {
        selectCategory(button.dataset.category || "all");
    });
});

$("searchInput")?.addEventListener("input", displayProducts);

/* SHOP BY CATEGORY CARDS */

const categoryCards = [
    { selector: ".category-electronics", category: "electronics" },
    { selector: ".category-fashion", category: "fashion" },
    { selector: ".category-accessories", category: "accessories" },
    { selector: ".category-living", category: "home" }
];

categoryCards.forEach(item => {
    document.querySelectorAll(item.selector).forEach(card => {
        card.addEventListener("click", () => {
            selectCategory(item.category);
        });
    });
});

/* WISHLIST */

function toggleWishlist(id) {
    id = Number(id);

    if (wishlist.includes(id)) {
        wishlist = wishlist.filter(item => item !== id);
    } else {
        wishlist.push(id);
    }

    localStorage.setItem("wishlist", JSON.stringify(wishlist));
    displayProducts();
}

/* CART */

async function addToCart(productId) {
    if (!token) {
        showAccount();
        setMessage("Please login before adding products to your cart.");
        return;
    }

    try {
        await request("/cart", {
            method: "POST",
            body: JSON.stringify({
                product_id: productId,
                quantity: 1
            })
        });

        await updateCart();
        alert("Product added to cart!");
    } catch (error) {
        alert(error.message);
    }
}

async function updateCart() {
    if (!token) {
        cart = [];
        updateCartCount();
        return;
    }

    try {
        cart = await request("/cart");
        renderCart();
        updateCartCount();
    } catch (error) {
        console.error(error);
    }
}

function updateCartCount() {
    const count = $("cartCount");

    if (count) {
        count.textContent = cart.reduce(
            (total, item) => total + Number(item.quantity || 0), 0
        );
    }
}

function renderCart() {
    const container = $("cartItems");
    const totalElement = $("cartTotal");

    if (!container) return;

    if (!cart.length) {
        container.innerHTML = "<p>Your cart is empty.</p>";
        if (totalElement) totalElement.textContent = "$0.00";
        return;
    }

    container.innerHTML = cart.map(item => `
        <div class="cart-item">
            <div>
                <strong>${escapeHTML(item.name || item.product_name || "Product")}</strong>
                <p>${money(item.price)} × ${Number(item.quantity)}</p>
            </div>
            <button onclick="removeCartItem(${Number(item.id || item.product_id)})">
                Remove
            </button>
        </div>
    `).join("");

    const total = cart.reduce(
        (sum, item) => sum + Number(item.price) * Number(item.quantity), 0
    );

    if (totalElement) totalElement.textContent = money(total);
}

async function removeCartItem(id) {
    try {
        await request(`/cart/${id}`, { method: "DELETE" });
        await updateCart();
    } catch (error) {
        alert(error.message);
    }
}

/* ACCOUNT */

function showAccount() {
    $("accountSection")?.classList.add("active");
}

function hideAccount() {
    $("accountSection")?.classList.remove("active");
}

function setMessage(message) {
    const element = $("authMessage");
    if (element) element.textContent = message;
}

$("accountBtn")?.addEventListener("click", showAccount);
$("footerAccountBtn")?.addEventListener("click", showAccount);
$("closeAccount")?.addEventListener("click", hideAccount);

$("toggleAuth")?.addEventListener("click", () => {
    isRegistering = !isRegistering;

    $("accountTitle").textContent =
        isRegistering ? "Create Account" : "Welcome Back";

    $("accountDescription").textContent =
        isRegistering
            ? "Join our NOVASTORE community."
            : "Login to continue shopping.";

    $("nameInput").style.display = isRegistering ? "block" : "none";

    $("authSubmit").textContent =
        isRegistering ? "Register" : "Login";

    $("toggleAuth").textContent =
        isRegistering
            ? "Already have an account? Login"
            : "Create an account";
});

$("authForm")?.addEventListener("submit", async event => {
    event.preventDefault();

    const name = $("nameInput").value.trim();
    const email = $("emailInput").value.trim();
    const password = $("passwordInput").value;

    try {
        const endpoint = isRegistering ? "/register" : "/login";

        const payload = isRegistering
            ? { name, email, password }
            : { email, password };

        const result = await request(endpoint, {
            method: "POST",
            body: JSON.stringify(payload)
        });

        token = result.access_token || "";
        localStorage.setItem("token", token);

        setMessage("Login successful!");
        hideAccount();

        $("authForm").reset();
        await updateCart();
        await loadOrders();

    } catch (error) {
        setMessage(error.message);
    }
});

/* LOGOUT */

$("logoutBtn")?.addEventListener("click", () => {
    token = "";
    cart = [];

    localStorage.removeItem("token");

    updateCartCount();
    hideAccount();

    alert("You have logged out.");
});

/* CART PANEL */

function showCart() {
    $("cartSection")?.classList.add("active");
    updateCart();
}

function hideCart() {
    $("cartSection")?.classList.remove("active");
}

$("cartBtn")?.addEventListener("click", showCart);
$("footerCartBtn")?.addEventListener("click", showCart);
$("closeCart")?.addEventListener("click", hideCart);

/* CHECKOUT */

$("checkoutBtn")?.addEventListener("click", async () => {
    if (!token) {
        hideCart();
        showAccount();
        setMessage("Please login before checkout.");
        return;
    }

    if (!cart.length) {
        $("cartMessage").textContent = "Your cart is empty.";
        return;
    }

    try {
        const result = await request("/checkout", {
            method: "POST",
            body: JSON.stringify({})
        });

        if (result.checkout_url) {
            window.location.href = result.checkout_url;
        } else {
            $("cartMessage").textContent =
                "Checkout session could not be created.";
        }

    } catch (error) {
        $("cartMessage").textContent = error.message;
    }
});

/* ORDER HISTORY */

async function loadOrders() {
    const container = $("ordersList");
    if (!container || !token) return;

    try {
        const orders = await request("/orders");

        if (!orders.length) {
            container.innerHTML = "<p>No orders yet.</p>";
            return;
        }

        container.innerHTML = orders.map(order => `
            <div class="order-card">
                <strong>Order #${Number(order.id)}</strong>
                <p>Status: ${escapeHTML(order.payment_status || order.status || "Processing")}</p>
                <p>Total: ${money(order.total ?? order.total_amount)}</p>
            </div>
        `).join("");

    } catch (error) {
        container.innerHTML = `<p>${escapeHTML(error.message)}</p>`;
    }
}

/* PAYMENT RETURN */

async function checkPaymentReturn() {
    const params = new URLSearchParams(window.location.search);
    const payment = params.get("payment");

    if (payment === "success") {
        alert("Payment completed! Your order status will update shortly.");
        await updateCart();
        await loadOrders();

        window.history.replaceState(
            {},
            document.title,
            window.location.pathname
        );
    }

    if (payment === "cancelled") {
        alert("Checkout was cancelled.");

        window.history.replaceState(
            {},
            document.title,
            window.location.pathname
        );
    }
}

/* INITIALIZE */

async function initializeStore() {
    await loadProducts();

    if (token) {
        await updateCart();
        await loadOrders();
    }

    await checkPaymentReturn();
}

initializeStore();
