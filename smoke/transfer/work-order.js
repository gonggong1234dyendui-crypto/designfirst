// Frozen component contract shared by the baseline and repaired page.
class WorkOrder extends HTMLElement {
  connectedCallback() {
    if (this.firstElementChild) return;
    this.innerHTML = `<form><dl><dt>Tray</dt><dd>Leaf impressions · 04</dd>
      <dt>Destination</dt><dd>Reading room</dd></dl>
      <div class="actions"><button type="submit">Confirm transfer to the reading room coordinator</button>
      <button type="reset">Reset</button></div><p role="status"></p></form>`;
    const status = this.querySelector('[role=status]');
    this.querySelector('form').addEventListener('submit', event => {
      event.preventDefault();
      status.textContent = 'Transfer confirmed.';
    });
    this.querySelector('form').addEventListener('reset', () => { status.textContent = ''; });
  }
}
customElements.define('work-order', WorkOrder);
