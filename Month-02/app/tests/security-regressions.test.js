'use strict';

const request = require('supertest');
const jwt = require('jsonwebtoken');
const app = require('../src/app');
const config = require('../src/config');
const store = require('../src/models/store');

const account = (email) => ({ email, password: 'TestOnly!234', firstName: 'Sample', lastName: 'User' });
const auth = (token) => ({ Authorization: `Bearer ${token}` });
const shippingAddress = { street: '10 Demo Lane', city: 'Test City', state: 'Demo', postalCode: '00000', country: 'TEST' };

describe('Defensive regression checks (local, synthetic data)', () => {
  let customer;
  let admin;
  beforeAll(async () => {
    const res = await request(app).post('/api/auth/register').send(account('regression@example.test'));
    expect(res.status).toBe(201);
    customer = res.body.data;
    admin = jwt.sign({ sub: 'fixture-admin', role: 'admin', type: 'access' }, config.jwt.secret, { expiresIn: '1h' });
  });

  test('refresh token cannot authenticate a protected route; refresh exchange works', async () => {
    expect((await request(app).get('/api/cart').set(auth(customer.refreshToken))).status).toBe(401);
    const res = await request(app).post('/api/auth/refresh').send({ refreshToken: customer.refreshToken });
    expect(res.status).toBe(200);
    expect((await request(app).get('/api/cart').set(auth(res.body.data.accessToken))).status).toBe(200);
  });

  test('access token cannot be exchanged as a refresh token', async () => {
    expect((await request(app).post('/api/auth/refresh').send({ refreshToken: customer.accessToken })).status).toBe(401);
  });

  test('registration validation never reflects rejected password', async () => {
    const password = 'private-test';
    const res = await request(app).post('/api/auth/register').send({ ...account('rejected@example.test'), password });
    expect(res.status).toBe(400);
    expect(JSON.stringify(res.body)).not.toContain(password);
  });

  test('overlong bcrypt inputs are explicitly rejected', async () => {
    const res = await request(app).post('/api/auth/register').send({ ...account('long@example.test'), password: 'Test!1' + 'a'.repeat(80) });
    expect(res.status).toBe(400);
  });

  test('concurrent duplicate registration inserts just one account', async () => {
    const body = account('duplicate@example.test');
    const results = await Promise.all([request(app).post('/api/auth/register').send(body), request(app).post('/api/auth/register').send(body)]);
    expect(results.map(x => x.status).sort()).toEqual([201, 409]);
    expect([...store.users.values()].filter(x => x.email === body.email)).toHaveLength(1);
  });

  test('cart normalizes string quantities and removes on zero', async () => {
    const productId = [...store.products.keys()][0];
    let res = await request(app).post('/api/cart/items').set(auth(customer.accessToken)).send({ productId, quantity: '2' });
    expect(res.status).toBe(200);
    const itemId = res.body.data.cart.items[0].id;
    res = await request(app).post('/api/cart/items').set(auth(customer.accessToken)).send({ productId, quantity: '1' });
    expect(res.body.data.cart.items[0].quantity).toBe(3);
    res = await request(app).patch(`/api/cart/items/${itemId}`).set(auth(customer.accessToken)).send({ quantity: '0' });
    expect(res.body.data.cart.items).toHaveLength(0);
    expect(res.body.data.cart.totals.total).toBe(0);
  });

  test('product updates validate field types and normalize numeric values', async () => {
    const productId = [...store.products.keys()][1];
    let res = await request(app).put(`/api/products/${productId}`).set(auth(admin)).send({ tags: [7] });
    expect(res.status).toBe(400);
    res = await request(app).put(`/api/products/${productId}`).set(auth(admin)).send({ price: '19.99', stock: '25' });
    expect(res.status).toBe(200);
    expect(res.body.data.product.price).toBe(19.99);
    expect(res.body.data.product.stock).toBe(25);
  });

  test('customer isolation, simulated payment and cancellation restores stock once', async () => {
    const other = await request(app).post('/api/auth/register').send(account('other@example.test'));
    const product = [...store.products.values()][1];
    const originalStock = product.stock;
    await request(app).post('/api/cart/items').set(auth(customer.accessToken)).send({ productId: product.id, quantity: 2 });
    const created = await request(app).post('/api/orders').set(auth(customer.accessToken)).send({ shippingAddress, paymentMethod: 'card' });
    expect(created.status).toBe(201);
    const order = created.body.data.order;
    expect(order.paymentStatus).toBe('simulated');
    expect(product.stock).toBe(originalStock - 2);
    expect((await request(app).get(`/api/orders/${order.id}`).set(auth(other.body.data.accessToken))).status).toBe(403);
    expect((await request(app).patch(`/api/orders/${order.id}/status`).set(auth(admin)).send({ status: 'cancelled' })).status).toBe(200);
    expect(product.stock).toBe(originalStock);
    expect((await request(app).post(`/api/orders/${order.id}/cancel`).set(auth(customer.accessToken))).status).toBe(400);
    expect((await request(app).patch(`/api/orders/${order.id}/status`).set(auth(admin)).send({ status: 'confirmed' })).status).toBe(400);
    expect(product.stock).toBe(originalStock);
  });
});
