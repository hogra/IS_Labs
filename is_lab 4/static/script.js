function openModal() {
    const modal = document.getElementById('modal');
    if (modal) {
        document.getElementById('modalTitle').innerText = "Новый сотрудник";
        document.getElementById('f-id').value = "";
        document.getElementById('f-last').value = "";
        document.getElementById('f-first').value = "";
        document.getElementById('f-pos').value = "";
        document.getElementById('f-addr').value = "";
        document.getElementById('f-work').value = "";
        document.getElementById('f-pers').value = "";

        modal.classList.remove('hidden');
    }
}

function closeModal() {
    const modal = document.getElementById('modal');
    if (modal) modal.classList.add('hidden');
}

function editEmployee(id, last, first, pos, addr, pers, work) {
    const modal = document.getElementById('modal');
    if (modal) {
        document.getElementById('modalTitle').innerText = "Редактирование";
        document.getElementById('f-id').value = id;
        document.getElementById('f-last').value = last;
        document.getElementById('f-first').value = first;
        document.getElementById('f-pos').value = pos;
        document.getElementById('f-addr').value = addr;
        document.getElementById('f-work').value = work;
        document.getElementById('f-pers').value = pers;

        modal.classList.remove('hidden');
    }
}

window.onclick = function(event) {
    const modal = document.getElementById('modal');
    if (event.target == modal) {
        closeModal();
    }
}