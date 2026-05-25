const searchInput = document.getElementById('clientSearch');
const clientDataCard = document.getElementById('clientDataCard');
const searchStatus = document.getElementById('searchStatus');
const btnNextAction = document.getElementById('btnNextAction');
const step1 = document.getElementById('step1');

const step2 = document.getElementById('step2');
const btnChangeClient = document.getElementById('btnChangeClient');
const activeClientName = document.getElementById('activeClientName');
const productsTableBody = document.getElementById('productsTableBody');
const productSearch = document.getElementById('productSearch');
const transactionTypeSelect = document.getElementById('transactionType');

// ЭЛЕМЕНТЫ КОРЗИНЫ
const outboundSection = document.getElementById('outboundSection');
const inboundSection = document.getElementById('inboundSection');
const cartOutBody = document.getElementById('cartOutBody');
const cartInBody = document.getElementById('cartInBody');
const cartOutTotal = document.getElementById('cartOutTotal');
const cartInTotal = document.getElementById('cartInTotal');
const btnCheckout = document.getElementById('btnCheckout');
const cartWarning = document.getElementById('cartWarning');

// АУДИО УВЕДОМЛЕНИЕ
const errorAudio = new Audio('https://actions.google.com/google_terminal/beep.mp3');

// СТАТ
let currentClient = {
    balance: 0,
    creditLimit: 0,
    debt: 0,
    remainingCredit: 0
};
let cartOut = {};
let cartIn = {};

if (searchInput) {
    searchInput.addEventListener('input', function() {
        const query = this.value.trim();
        if (query.length < 2) {
            clientDataCard.style.display = 'none';
            searchStatus.textContent = 'Введите минимум 2 символа...';
            btnNextAction.disabled = true;
            return;
        }
        searchStatus.textContent = 'Поиск...';

        fetch(`/api/search/?q=${encodeURIComponent(query)}`)
            .then(res => res.json())
            .then(data => {
                if (data.found) {
                    searchStatus.innerHTML = `<span class="text-success fw-bold">✓ Клиент найден</span>`;
                    document.getElementById('dispName').textContent = data.name;
                    document.getElementById('dispTotalPurchases').textContent = data.total_purchases + ' руб.';
                    document.getElementById('dispCurrentBalance').textContent = data.current_balance + ' руб.';
                    document.getElementById('dispCreditLimit').textContent = data.credit_limit + ' руб.';

                    const limit = parseFloat(data.credit_limit);
                    const debt = parseFloat(data.current_debt);
                    const debtEl = document.getElementById('dispCurrentDebt');
                    const remEl = document.getElementById('dispRemainingCredit');

                    debtEl.textContent = data.current_debt + ' руб.';
                    remEl.textContent = data.remaining_credit + ' руб.';

                    currentClient.balance = parseFloat(data.current_balance);
                    currentClient.creditLimit = limit;
                    currentClient.debt = debt;
                    currentClient.remainingCredit = parseFloat(data.remaining_credit);

                    activeClientName.textContent = data.name;
                    document.getElementById('activeClientBal').textContent = data.current_balance;
                    document.getElementById('activeClientCred').textContent = data.remaining_credit;
                    document.getElementById('activeClientDebt').textContent = data.current_debt;

                    clientDataCard.style.display = 'block';
                    btnNextAction.disabled = false;
                } else {
                    searchStatus.innerHTML = `<span class="text-danger">Клиент не найден.</span>`;
                    clientDataCard.style.display = 'none';
                    btnNextAction.disabled = true;
                }
            })
            .catch(err => console.error(err));
    });
}

if (btnNextAction) {
    btnNextAction.addEventListener('click', () => {
        step1.style.display = 'none';
        step2.style.display = 'block';
        resetCarts();
    });
}

if (btnChangeClient) {
    btnChangeClient.addEventListener('click', () => {
        step2.style.display = 'none';
        step1.style.display = 'block';
    });
}

transactionTypeSelect.addEventListener('change', () => {
    resetCarts();
});

function resetCarts() {
    cartOut = {};
    cartIn = {};
    updateCartUI();
    loadProducts(productSearch.value);
}

// ТАБЛИЦА ТОВАРОВ
function loadProducts(query = '') {
    if (!productsTableBody) return;
    const tType = transactionTypeSelect.value;

    fetch(`/api/products/?q=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(data => {
            productsTableBody.innerHTML = '';
            data.products.forEach(p => {
                const qtyInCart = cartOut[p.id] ? cartOut[p.id].qty : 0;
                const displayStock = p.stock - qtyInCart;

                const tr = document.createElement('tr');
                tr.id = `product_row_${p.id}`;

                tr.innerHTML = `
                    <td class="fw-bold">${p.name}</td>
                    <td id="price_${p.id}">${p.price} руб.</td>
                    <td id="stock_display_${p.id}" class="fw-bold text-success">${displayStock} шт.</td>
                    <td>
                        <input type="number" id="qty_input_${p.id}"
                               class="form-control form-control-sm d-inline-block text-center"
                               style="width: 80px;" value="1" min="1"
                               oninput="validateProductRow(${p.id}, ${p.price}, ${displayStock})">
                    </td>
                    <td id="row_total_${p.id}" class="fw-bold">0.00 руб.</td>
                    <td class="text-end">
                        <button class="btn btn-sm btn-primary" id="add_btn_${p.id}"
                                onclick="handleAddToCart(${p.id}, '${p.name}', ${p.price}, ${p.stock})">
                            Добавить
                        </button>
                    </td>
                `;
                productsTableBody.appendChild(tr);

                validateProductRow(p.id, p.price, displayStock);
            });
        });
}


window.validateProductRow = function(id, price, stock) {
    const input = document.getElementById(`qty_input_${id}`);
    const stockDisplay = document.getElementById(`stock_display_${id}`);
    const rowTotal = document.getElementById(`row_total_${id}`);
    const addBtn = document.getElementById(`add_btn_${id}`);

    const val = parseInt(input.value) || 0;

    // Расчет суммы строки (Цена * Кол-во)
    const total = (val * price).toFixed(2);
    rowTotal.textContent = `${total} руб.`;

    // Цветовая индикация остатка и звук
    if (val > stock) {
        stockDisplay.classList.replace('text-success', 'text-danger');
        addBtn.disabled = true;
        if (!input.dataset.warned) {
            errorAudio.play().catch(e => console.log("Sound blocked by browser"));
            input.dataset.warned = "true";
        }
    } else {
        stockDisplay.classList.replace('text-danger', 'text-success');
        addBtn.disabled = val <= 0;
        delete input.dataset.warned;
    }
};

window.handleAddToCart = function(id, name, price, stock) {
    const input = document.getElementById(`qty_input_${id}`);
    const qty = parseInt(input.value);
    const type = (transactionTypeSelect.value === 'offset') ? 'in' : 'out';

    addToCart(id, name, price, stock, type, qty);
};

function addToCart(id, name, price, maxStock, type, qty) {
    let targetCart = type === 'out' ? cartOut : cartIn;

    if (type === 'out') {
        const currentInCart = targetCart[id] ? targetCart[id].qty : 0;
        if (currentInCart + qty > maxStock) {
            alert(`Превышен остаток!`);
            return;
        }
    }

    if (!targetCart[id]) {
        targetCart[id] = { name, price, qty: 0 };
    }
    targetCart[id].qty += qty;

    updateCartUI();
    loadProducts(productSearch.value);
}

function removeFromCart(id, type) {
    let targetCart = type === 'out' ? cartOut : cartIn;
    if (targetCart[id]) {
        targetCart[id].qty--;
        if (targetCart[id].qty <= 0) delete targetCart[id];
        updateCartUI();
        loadProducts(productSearch.value);
    }
}

function renderCartItems(cartObj, container, type) {
    container.innerHTML = '';
    let total = 0;
    const keys = Object.keys(cartObj);

    if (keys.length === 0) {
        container.innerHTML = '<div class="text-muted small text-center">Корзина пуста</div>';
        return total;
    }

    keys.forEach(id => {
        const item = cartObj[id];
        const subtotal = item.price * item.qty;
        total += subtotal;

        const div = document.createElement('div');
        div.className = 'd-flex justify-content-between align-items-center border-bottom pb-1 mb-1 small';
        div.innerHTML = `
            <div class="text-truncate" style="width: 100px;">${item.name}</div>
            <div class="text-muted">${item.qty} x ${item.price} = ${subtotal.toFixed(2)}</div>
            <button class="btn btn-sm btn-outline-danger p-0 px-1" onclick="removeFromCart(${id}, '${type}')">×</button>
        `;
        container.appendChild(div);
    });
    return total;
}

function updateCartUI() {
    const tType = transactionTypeSelect.value;

    if (tType === 'offset') {
        outboundSection.style.display = 'none';
        inboundSection.style.display = 'block';
    } else if (tType === 'barter') {
        outboundSection.style.display = 'block';
        inboundSection.style.display = 'block';
    } else {
        outboundSection.style.display = 'block';
        inboundSection.style.display = 'none';
    }

    let totOut = renderCartItems(cartOut, cartOutBody, 'out');
    let totIn = renderCartItems(cartIn, cartInBody, 'in');

    cartOutTotal.textContent = totOut.toFixed(2) + ' руб.';
    cartInTotal.textContent = totIn.toFixed(2) + ' руб.';

    let isValid = false;
    let wMsg = '';

    if (tType === 'cash') isValid = totOut > 0;
    else if (tType === 'cashless') {
        if (totOut > currentClient.balance) wMsg = 'Недостаточно средств!';
        else isValid = totOut > 0;
    } else if (tType === 'credit') {
        if (totOut > (currentClient.balance + currentClient.remainingCredit)) wMsg = 'Превышен лимит!';
        else isValid = totOut > 0;
    } else if (tType === 'barter') {
        if (totOut > 0 && totOut.toFixed(2) === totIn.toFixed(2)) isValid = true;
        else wMsg = 'Суммы должны совпадать!';
    } else if (tType === 'offset') {
        if (totIn > currentClient.debt) wMsg = 'Сумма больше долга!';
        else isValid = totIn > 0;
    }

    if (wMsg) {
        cartWarning.textContent = wMsg;
        cartWarning.style.display = 'block';
        btnCheckout.disabled = true;
    } else {
        cartWarning.style.display = 'none';
        btnCheckout.disabled = !isValid;
    }
}

if (btnCheckout) {
    btnCheckout.addEventListener('click', () => {
        const payload = {
            client_name: activeClientName.textContent,
            transaction_type: transactionTypeSelect.value,
            items_out: Object.keys(cartOut).map(id => ({ id, qty: cartOut[id].qty, price: cartOut[id].price })),
            items_in: Object.keys(cartIn).map(id => ({ id, qty: cartIn[id].qty, price: cartIn[id].price }))
        };

        btnCheckout.disabled = true;
        fetch('/api/checkout/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                alert(`Операция №${data.order_id} завершена успешно!`);
                location.reload();
            } else {
                alert(`Ошибка: ${data.error}`);
                btnCheckout.disabled = false;
            }
        });
    });
}

if (productSearch) productSearch.addEventListener('input', function() { loadProducts(this.value.trim()); });

// --- ВСПОМОГАТЕЛЬНЫЙ СКЛАД ---
const btnOpenWarehouse = document.getElementById('btnOpenWarehouse');
const warehouseTableBody = document.getElementById('warehouseTableBody');
if (btnOpenWarehouse) {
    btnOpenWarehouse.addEventListener('click', () => {
        const modal = new bootstrap.Modal(document.getElementById('warehouseModal'));
        modal.show();
        fetch('/api/products/')
            .then(res => res.json())
            .then(data => {
                warehouseTableBody.innerHTML = '';
                data.products.forEach(p => {
                    warehouseTableBody.innerHTML += `<tr><td>#${p.id}</td><td>${p.name}</td><td>${p.price}</td><td>${p.stock}</td></tr>`;
                });
            });
    });
}

// ОТЧЕТ ПО КЛИЕНТАМ И ИХ ЗАКАЗАМ
const btnOpenReport = document.getElementById('btnOpenReport');
const reportTableBody = document.getElementById('reportTableBody');
let reportModalInstance = null;

if (btnOpenReport) {
    btnOpenReport.addEventListener('click', () => {
        if (!reportModalInstance) {
            reportModalInstance = new bootstrap.Modal(document.getElementById('reportModal'));
        }
        reportModalInstance.show();
        loadReportData();
    });
}

function loadReportData() {
    if (!reportTableBody) return;
    reportTableBody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">Формирование отчета...</td></tr>';

    fetch('/api/reports/client-orders/')
        .then(res => res.json())
        .then(data => {
            reportTableBody.innerHTML = '';

            if (!data.orders || data.orders.length === 0) {
                reportTableBody.innerHTML = '<tr><td colspan="5" class="text-center text-danger">Нет данных о заказах</td></tr>';
                return;
            }

            let grandTotal = 0;

            data.orders.forEach(order => {
                const tr = document.createElement('tr');
                const calculatedSum = parseFloat(order.calculated_total);
                grandTotal += calculatedSum;

                tr.innerHTML = `
                    <td class="text-muted">#${order.order_id}</td>
                    <td class="fw-bold">${order.client_name}</td>
                    <td>${order.date}</td>
                    <td>${order.items_count}</td>
                    <td class="fw-bold text-primary">${calculatedSum.toFixed(2)} руб.</td>
                `;
                reportTableBody.appendChild(tr);
            });

            const totalTr = document.createElement('tr');
            totalTr.className = 'table-warning fw-bold fs-5';
            totalTr.innerHTML = `
                <td colspan="4" class="text-end">ИТОГО ПО ВСЕМ КЛИЕНТАМ:</td>
                <td class="text-danger">${grandTotal.toFixed(2)} руб.</td>
            `;
            reportTableBody.appendChild(totalTr);
        })
        .catch(err => {
            // если API еще не готово
            console.warn('API /api/reports/client-orders/ не найдено, используем моковые данные для показа логики вычисляемого поля.');
            renderMockReportData();
        });
}

// если сервер еще не настроен
function renderMockReportData() {
    const mockData = {
        orders: [
            { order_id: 101, client_name: 'Иванов Иван', date: '2023-10-25 14:30', items_count: 5, calculated_total: 12500.00 },
            { order_id: 102, client_name: 'Петров Петр', date: '2023-10-26 09:15', items_count: 2, calculated_total: 3400.50 },
            { order_id: 103, client_name: 'Иванов Иван', date: '2023-10-26 16:00', items_count: 1, calculated_total: 800.00 }
        ]
    };

    reportTableBody.innerHTML = '';
    let grandTotal = 0;

    mockData.orders.forEach(order => {
        const tr = document.createElement('tr');
        grandTotal += order.calculated_total;
        tr.innerHTML = `
            <td class="text-muted">#${order.order_id}</td>
            <td class="fw-bold">${order.client_name}</td>
            <td>${order.date}</td>
            <td>${order.items_count}</td>
            <td class="fw-bold text-primary">${order.calculated_total.toFixed(2)} руб.</td>
        `;
        reportTableBody.appendChild(tr);
    });

    const totalTr = document.createElement('tr');
    totalTr.className = 'table-warning fw-bold fs-5';
    totalTr.innerHTML = `
        <td colspan="4" class="text-end">ИТОГО ПО ВСЕМ КЛИЕНТАМ:</td>
        <td class="text-danger">${grandTotal.toFixed(2)} руб.</td>
    `;
    reportTableBody.appendChild(totalTr);
}