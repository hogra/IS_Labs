/**
 * ERP Frontend Module
 * Updated with Edit and Delete functionality
 */

const API_BASE = '/api';

async function callApi(endpoint, method = 'GET', data = null) {
    try {
        const config = {
            method,
            headers: { 'Content-Type': 'application/json' }
        };
        if (data) config.body = JSON.stringify(data);

        const res = await fetch(`${API_BASE}${endpoint}`, config);
        if (!res.ok) throw new Error(`API Error: ${res.status}`);
        return await res.json();
    } catch (err) {
        console.error(err);
        alert('Ошибка связи с сервером');
    }
}

function switchTab(tab) {
    ['assets', 'contractors'].forEach(t => {
        document.getElementById(`view-${t}`).classList.add('hidden');
        document.getElementById(`tab-${t}`).className = 'px-8 py-4 font-medium transition-all text-slate-500 hover:bg-slate-100';
    });

    document.getElementById(`view-${tab}`).classList.remove('hidden');
    document.getElementById(`tab-${tab}`).className = 'px-8 py-4 font-medium transition-all border-b-2 border-blue-600 bg-white text-blue-700';

    tab === 'assets' ? loadAssets() : loadContractors();
}

// --- ASSETS LOGIC ---

async function loadDepartments() {
    const data = await callApi('/departments');
    const el = document.getElementById('os-dept');
    if (data) el.innerHTML = data.map(d => `<option value="${d.id}">${d.name} (${d.code})</option>`).join('');
}

async function loadAssets() {
    const data = await callApi('/assets');
    const tbody = document.getElementById('table-assets');
    if (data) {
        tbody.innerHTML = data.map(a => `
            <tr class="hover:bg-slate-50 transition">
                <td class="p-4 text-slate-500 text-sm font-mono">${a.id}</td>
                <td class="p-4 font-medium">${a.name}</td>
                <td class="p-4 text-slate-600">${a.dept_name}</td>
                <td class="p-4"><span class="bg-slate-100 px-2 py-1 rounded font-mono text-xs text-slate-700">${a.internal_code || '---'}</span></td>
                <td class="p-4 text-right space-x-2">
                    <button onclick='editAsset(${JSON.stringify(a)})' class="text-blue-600 hover:underline text-sm">Редакт.</button>
                    <button onclick="deleteItem('assets', ${a.id})" class="text-red-600 hover:underline text-sm">Удалить</button>
                </td>
            </tr>
        `).join('');
    }
}

function editAsset(a) {
    document.getElementById('os-id').value = a.id;
    document.getElementById('os-name').value = a.name;
    document.getElementById('os-dept').value = a.department_id;
    document.getElementById('os-code').value = a.internal_code || '';

    document.getElementById('asset-form-title').innerText = "Редактирование ОС";
    document.getElementById('os-cancel-btn').classList.remove('hidden');
    document.getElementById('os-name').focus();
}

function resetAssetForm() {
    document.getElementById('os-id').value = '';
    document.getElementById('os-name').value = '';
    document.getElementById('os-code').value = '';
    document.getElementById('asset-form-title').innerText = "Карточка ОС";
    document.getElementById('os-cancel-btn').classList.add('hidden');
}

async function saveAsset() {
    const id = document.getElementById('os-id').value;
    const name = document.getElementById('os-name').value.trim();
    if (!name) return alert('Введите наименование ОС');

    const payload = {
        name,
        department_id: document.getElementById('os-dept').value,
        internal_code: document.getElementById('os-code').value
    };

    const method = id ? 'PUT' : 'POST';
    const endpoint = id ? `/assets/${id}` : '/assets';

    const res = await callApi(endpoint, method, payload);
    if (res) {
        resetAssetForm();
        loadAssets();
    }
}

// --- CONTRACTORS LOGIC ---

async function loadContractors() {
    const data = await callApi('/contractors');
    const tbody = document.getElementById('table-contractors');
    if (data) {
        tbody.innerHTML = data.map(c => `
            <tr class="hover:bg-slate-50 transition ${c.marked_for_deletion ? 'bg-red-50/50' : ''}">
                <td class="p-4 text-center font-bold text-red-500">${c.marked_for_deletion ? '✕' : ''}</td>
                <td class="p-4 text-sm font-mono text-slate-400">${c.id}</td>
                <td class="p-4 ${c.marked_for_deletion ? 'deleted-row' : 'font-medium'}">${c.name}</td>
                <td class="p-4 font-mono text-sm">${c.inn}</td>
                <td class="p-4 text-right space-x-2">
                    <button onclick='editContractor(${JSON.stringify(c)})' class="text-blue-600 hover:underline text-sm">Редакт.</button>
                    <button onclick="deleteItem('contractors', ${c.id})" class="text-red-600 hover:underline text-sm">Удалить</button>
                </td>
            </tr>
        `).join('');
    }
}

function editContractor(c) {
    document.getElementById('ca-id').value = c.id;
    document.getElementById('ca-name').value = c.name;
    document.getElementById('ca-inn').value = c.inn;

    document.getElementById('ca-form-title').innerText = "Редактирование контрагента";
    document.getElementById('ca-cancel-btn').classList.remove('hidden');
    document.getElementById('ca-name').focus();
}

function resetContractorForm() {
    document.getElementById('ca-id').value = '';
    document.getElementById('ca-name').value = '';
    document.getElementById('ca-inn').value = '';
    document.getElementById('ca-form-title').innerText = "Карточка контрагента";
    document.getElementById('ca-cancel-btn').classList.add('hidden');
}

async function saveContractor() {
    const id = document.getElementById('ca-id').value;
    const name = document.getElementById('ca-name').value.trim();
    const inn = document.getElementById('ca-inn').value.trim();

    if (!name || !inn) return alert('Заполните все поля!');

    const method = id ? 'PUT' : 'POST';
    const endpoint = id ? `/contractors/${id}` : '/contractors';

    const res = await callApi(endpoint, method, { name, inn });
    if (res) {
        resetContractorForm();
        loadContractors();
    }
}

// --- SHARED UTILS ---

async function deleteItem(type, id) {
    if (!confirm('Вы уверены, что хотите безвозвратно удалить эту запись?')) return;
    const res = await callApi(`/${type}/${id}`, 'DELETE');
    if (res) {
        type === 'assets' ? loadAssets() : loadContractors();
    }
}

async function generateInternalCode() {
    const deptId = document.getElementById('os-dept').value;
    const res = await callApi('/assets/generate_code', 'POST', { department_id: deptId });
    if (res) document.getElementById('os-code').value = res.code;
}

async function batchUpdateAssets() {
    const res = await callApi('/assets/batch_update', 'POST');
    if (res) { alert(`Обновлено: ${res.updated}`); loadAssets(); }
}

async function batchFindDuplicates() {
    const res = await callApi('/contractors/find_duplicates', 'POST');
    if (res) { alert(res.messages.length ? res.messages.join("\n") : "Дублей нет"); loadContractors(); }
}

async function checkINN() {
    const inn = document.getElementById('ca-inn').value.trim();
    if (!inn) return alert('Введите ИНН');
    const res = await callApi('/contractors/check_inn', 'POST', { inn });
    if (res && res.matches.length) alert("Найдены совпадения:\n" + res.matches.map(m => m.name).join("\n"));
    else alert("Совпадений нет");
}

document.addEventListener('DOMContentLoaded', () => {
    loadDepartments();
    loadAssets();
});