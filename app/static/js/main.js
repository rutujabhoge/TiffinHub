/**
 * TiffinHub Core JavaScript - Cart, Toasts, Checkout & UI Controls
 */

const Cart = {
  KEY: 'tiffinhub_cart_v1',

  getItems() {
    try {
      return JSON.parse(localStorage.getItem(this.KEY)) || [];
    } catch (e) {
      return [];
    }
  },

  saveItems(items) {
    localStorage.setItem(this.KEY, JSON.stringify(items));
    this.updateBadges();
    this.renderDrawer();
  },

  addItem(id, name, price, image_url = '', category = 'thali') {
    const items = this.getItems();
    const existing = items.find(it => it.id === id);
    if (existing) {
      existing.quantity += 1;
    } else {
      items.push({
        id: id,
        name: name,
        price: parseFloat(price),
        quantity: 1,
        image_url: image_url,
        category: category
      });
    }
    this.saveItems(items);
    showToast(`Added "${name}" to your dabba cart! 🍲`);
  },

  updateQuantity(id, change) {
    let items = this.getItems();
    const item = items.find(it => it.id === id);
    if (item) {
      item.quantity += change;
      if (item.quantity <= 0) {
        items = items.filter(it => it.id !== id);
      }
    }
    this.saveItems(items);
  },

  removeItem(id) {
    let items = this.getItems();
    items = items.filter(it => it.id !== id);
    this.saveItems(items);
    showToast('Item removed from cart.');
  },

  clear() {
    localStorage.removeItem(this.KEY);
    this.updateBadges();
    this.renderDrawer();
  },

  getTotalCount() {
    return this.getItems().reduce((sum, it) => sum + it.quantity, 0);
  },

  getSubtotal() {
    return this.getItems().reduce((sum, it) => sum + (it.price * it.quantity), 0);
  },

  updateBadges() {
    const count = this.getTotalCount();
    document.querySelectorAll('.cart-count-badge').forEach(el => {
      el.textContent = count;
      el.classList.toggle('hidden', count === 0);
    });
  },

  renderDrawer() {
    const drawerList = document.getElementById('cart-drawer-items');
    const emptyState = document.getElementById('cart-empty-state');
    const subtotalEl = document.getElementById('cart-subtotal');
    const deliveryEl = document.getElementById('cart-delivery-fee');
    const totalEl = document.getElementById('cart-total');
    const checkoutBtn = document.getElementById('cart-checkout-btn');

    if (!drawerList) return;

    const items = this.getItems();
    if (items.length === 0) {
      drawerList.innerHTML = '';
      if (emptyState) emptyState.classList.remove('hidden');
      if (subtotalEl) subtotalEl.textContent = '₹0';
      if (deliveryEl) deliveryEl.textContent = '₹0';
      if (totalEl) totalEl.textContent = '₹0';
      if (checkoutBtn) checkoutBtn.classList.add('opacity-50', 'pointer-events-none');
      return;
    }

    if (emptyState) emptyState.classList.add('hidden');
    if (checkoutBtn) checkoutBtn.classList.remove('opacity-50', 'pointer-events-none');

    const subtotal = this.getSubtotal();
    const delivery = subtotal >= 300 ? 0 : 30;
    const total = subtotal + delivery;

    if (subtotalEl) subtotalEl.textContent = `₹${subtotal.toFixed(0)}`;
    if (deliveryEl) deliveryEl.textContent = delivery === 0 ? 'FREE' : `₹${delivery}`;
    if (totalEl) totalEl.textContent = `₹${total.toFixed(0)}`;

    let html = '';
    items.forEach(it => {
      html += `
        <div class="flex items-center gap-3 p-3 bg-white rounded-xl border border-orange-100 shadow-sm">
          <img src="${it.image_url || 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=200'}" alt="${it.name}" class="w-14 h-14 object-cover rounded-lg shrink-0">
          <div class="flex-1 min-w-0">
            <h4 class="font-semibold text-gray-800 text-sm truncate">${it.name}</h4>
            <p class="text-orange-600 font-bold text-sm">₹${(it.price * it.quantity).toFixed(0)} <span class="text-xs text-gray-400 font-normal">(₹${it.price}/ea)</span></p>
            <div class="flex items-center gap-2 mt-1">
              <button onclick="Cart.updateQuantity('${it.id}', -1)" class="w-6 h-6 rounded bg-gray-100 hover:bg-orange-100 text-gray-700 font-bold text-xs flex items-center justify-center">−</button>
              <span class="text-xs font-bold text-gray-800 w-5 text-center">${it.quantity}</span>
              <button onclick="Cart.updateQuantity('${it.id}', 1)" class="w-6 h-6 rounded bg-gray-100 hover:bg-orange-100 text-gray-700 font-bold text-xs flex items-center justify-center">+</button>
            </div>
          </div>
          <button onclick="Cart.removeItem('${it.id}')" class="text-gray-400 hover:text-red-500 p-1" title="Remove">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
          </button>
        </div>
      `;
    });
    drawerList.innerHTML = html;
  }
};

// Toast Notifications
function showToast(message, type = 'success') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast-msg flex items-center gap-3 px-4 py-3 rounded-xl shadow-xl text-white text-sm font-medium ${
    type === 'error' ? 'bg-red-600' : (type === 'info' ? 'bg-blue-600' : 'bg-gray-900 border border-orange-500')
  }`;
  
  const icon = type === 'error' 
    ? '⚠️' 
    : (type === 'info' ? 'ℹ️' : '🍲');

  toast.innerHTML = `<span>${icon}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Drawer Toggle Controls
function toggleCartDrawer(open = null) {
  const drawer = document.getElementById('cart-drawer');
  const backdrop = document.getElementById('cart-backdrop');
  if (!drawer) return;

  const isCurrentlyOpen = !drawer.classList.contains('translate-x-full');
  const shouldOpen = open !== null ? open : !isCurrentlyOpen;

  if (shouldOpen) {
    drawer.classList.remove('translate-x-full');
    backdrop.classList.remove('hidden');
    Cart.renderDrawer();
  } else {
    drawer.classList.add('translate-x-full');
    backdrop.classList.add('hidden');
  }
}

// Global initialization
document.addEventListener('DOMContentLoaded', () => {
  Cart.updateBadges();
  Cart.renderDrawer();

  // Mobile menu toggle
  const mobileMenuBtn = document.getElementById('mobile-menu-btn');
  const mobileNav = document.getElementById('mobile-nav');
  if (mobileMenuBtn && mobileNav) {
    mobileMenuBtn.addEventListener('click', () => {
      mobileNav.classList.toggle('hidden');
    });
  }

  // Bind cart buttons
  document.querySelectorAll('.open-cart-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      toggleCartDrawer(true);
    });
  });

  const closeCartBtn = document.getElementById('close-cart-btn');
  const cartBackdrop = document.getElementById('cart-backdrop');
  if (closeCartBtn) closeCartBtn.addEventListener('click', () => toggleCartDrawer(false));
  if (cartBackdrop) cartBackdrop.addEventListener('click', () => toggleCartDrawer(false));
});
