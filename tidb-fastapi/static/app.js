const rows = document.querySelector('#employeeRows');
const count = document.querySelector('#employeeCount');
const emptyState = document.querySelector('#emptyState');
const searchInput = document.querySelector('#searchInput');
const dialog = document.querySelector('#employeeDialog');
const form = document.querySelector('#employeeForm');
const toast = document.querySelector('#toast');

let employees = [];

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(error.detail || 'Request failed');
  }

  return response.status === 204 ? null : response.json();
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('visible');
  window.clearTimeout(showToast.timeout);
  showToast.timeout = window.setTimeout(() => toast.classList.remove('visible'), 2600);
}

function initials(name) {
  return name.split(/\s+/).slice(0, 2).map(part => part[0]).join('').toUpperCase();
}

function formatSalary(value) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD', maximumFractionDigits: 0,
  }).format(value);
}

function render() {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = employees.filter(employee =>
    `${employee.name} ${employee.desig}`.toLowerCase().includes(query)
  );

  count.textContent = `${filtered.length} employee${filtered.length === 1 ? '' : 's'}`;
  emptyState.hidden = filtered.length !== 0;
  rows.replaceChildren(...filtered.map(employee => {
    const row = document.createElement('div');
    row.className = 'employee-row';
    row.innerHTML = `
      <div class="employee-name"><span class="avatar">${initials(employee.name)}</span><span></span></div>
      <span class="age">${employee.age}</span>
      <span class="role">${employee.desig}</span>
      <span class="salary">${formatSalary(employee.salary)}</span>
      <div class="row-actions">
        <button class="icon-button edit-button" type="button" aria-label="Edit ${employee.name}" title="Edit">✎</button>
        <button class="icon-button delete-button" type="button" aria-label="Delete ${employee.name}" title="Delete">×</button>
      </div>`;

    row.querySelector('.employee-name span:last-child').textContent = employee.name;
    row.querySelector('.edit-button').addEventListener('click', () => openEditor(employee));
    row.querySelector('.delete-button').addEventListener('click', () => removeEmployee(employee));
    return row;
  }));
}

async function loadEmployees() {
  try {
    employees = await api('/employees');
    render();
  } catch (error) {
    rows.innerHTML = '';
    emptyState.hidden = false;
    emptyState.textContent = `Could not load employees: ${error.message}`;
  }
}

function openEditor(employee = null) {
  form.reset();
  document.querySelector('#employeeId').value = employee?.id ?? '';
  document.querySelector('#dialogTitle').textContent = employee ? 'Edit employee' : 'Add employee';
  document.querySelector('#nameInput').value = employee?.name ?? '';
  document.querySelector('#ageInput').value = employee?.age ?? '';
  document.querySelector('#salaryInput').value = employee?.salary ?? '';
  document.querySelector('#designationInput').value = employee?.desig ?? '';
  dialog.showModal();
  document.querySelector('#nameInput').focus();
}

async function removeEmployee(employee) {
  if (!window.confirm(`Delete ${employee.name}?`)) return;

  try {
    await api(`/employees/${employee.id}`, { method: 'DELETE' });
    await loadEmployees();
    showToast(`${employee.name} deleted`);
  } catch (error) {
    showToast(error.message);
  }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const id = document.querySelector('#employeeId').value;
  const payload = {
    name: document.querySelector('#nameInput').value.trim(),
    age: Number(document.querySelector('#ageInput').value),
    salary: Number(document.querySelector('#salaryInput').value),
    desig: document.querySelector('#designationInput').value.trim(),
  };

  try {
    await api(id ? `/employees/${id}` : '/employees', {
      method: id ? 'PUT' : 'POST',
      body: JSON.stringify(payload),
    });
    dialog.close();
    await loadEmployees();
    showToast(id ? 'Employee updated' : 'Employee added');
  } catch (error) {
    showToast(error.message);
  }
});

document.querySelector('#addButton').addEventListener('click', () => openEditor());
document.querySelector('#closeButton').addEventListener('click', () => dialog.close());
document.querySelector('#cancelButton').addEventListener('click', () => dialog.close());
searchInput.addEventListener('input', render);
loadEmployees();
