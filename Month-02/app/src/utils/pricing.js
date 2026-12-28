'use strict';

// Prices are two-decimal currency amounts; round each unit once into integer cents.
const lineSubtotal = (item) => Math.round(item.price * 100) * item.quantity;
const calculateTotals = (items) => {
  const subtotal = items.reduce((sum, item) => sum + lineSubtotal(item), 0);
  const tax = Math.round(subtotal * 0.08);
  const shipping = !items.length || subtotal >= 10000 ? 0 : 999;
  return {
    subtotal: subtotal / 100,
    tax: tax / 100,
    shipping: shipping / 100,
    total: (subtotal + tax + shipping) / 100,
    itemCount: items.reduce((sum, item) => sum + item.quantity, 0),
  };
};
module.exports = { lineSubtotal, calculateTotals };
