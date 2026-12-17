const byId = id => document.getElementById(id);
const dialog = document.querySelector('dialog');
const form = dialog.querySelector('form');
byId('direction').onchange = event => form.action = '/' + event.target.value;

function showForm(action, button) {
  const item = button ? JSON.parse(button.closest('tr').dataset.item) : {minimum:0, quantity:0};
  form.reset();
  form.action = '/' + action;
  form.querySelector('h2').textContent = {create:'Add item', edit:'Edit item', receive:'Adjust stock'}[action];
  for (const key of ['id','name','category','quantity','minimum']) {
    if (key in item) form.elements[key].value = item[key];
  }
  byId('details').hidden = byId('details').disabled = action === 'receive';
  byId('move').hidden = byId('move').disabled = action !== 'receive';
  byId('opening').hidden = action !== 'create';
  byId('remove').hidden = action !== 'edit';
  byId('remove').disabled = !!item.quantity;
  byId('remove').title = item.quantity ? 'Issue remaining stock first' : '';
  form.querySelector('p').textContent = item.name + ' · ' + item.quantity + ' available';
  dialog.showModal();
}

byId('search').oninput = byId('filter').onchange = () => {
  const query = byId('search').value.toLowerCase().trim();
  const status = byId('filter').value;
  for (const row of document.querySelectorAll('tbody tr')) {
    row.hidden = (status && status !== row.dataset.state) ||
      !row.textContent.toLowerCase().includes(query);
  }
  byId('empty').hidden = !!document.querySelector('tbody tr:not([hidden])');
};
