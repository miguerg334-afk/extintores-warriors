document.addEventListener('DOMContentLoaded', () => {
  const yearEl = document.getElementById('year');
  if (yearEl) {
    yearEl.textContent = new Date().getFullYear();
  }

  const sectionProductos = document.getElementById('productos');
  const sectionDetalle = document.getElementById('detalle-producto');
  const btnVolver = document.getElementById('btn-volver');

  const detNombre = document.getElementById('det-nombre');
  const detImg = document.getElementById('det-img');
  const detDesc = document.getElementById('det-desc');
  const detPrecio = document.getElementById('det-precio');
  const inputIdProd = document.getElementById('id_producto');
  const inputPrecioUnit = document.getElementById('precio_unitario_val');
  const cantInput = document.getElementById('cant-input');
  const totalPagar = document.getElementById('total-pagar');
  const formCheckout = document.getElementById('form-checkout');

  const WHATSAPP_NUMBER = '573213846292';
  let precioActual = 0;
  let nombreActual = '';

  document.querySelectorAll('.btn-comprar').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      const data = e.currentTarget.dataset;

      nombreActual = data.nombre || '';
      detNombre.innerText = nombreActual;
      detImg.src = data.img || '';
      detDesc.innerText = data.desc || '';
      precioActual = parseFloat(data.precio || '0');

      detPrecio.innerText = `$${precioActual.toLocaleString('es-CO')} COP`;
      inputIdProd.value = data.id || '';
      inputPrecioUnit.value = precioActual;

      cantInput.value = 1;
      calcularTotal();

      sectionProductos.style.display = 'none';
      sectionDetalle.style.display = 'block';
      sectionDetalle.scrollIntoView({ behavior: 'smooth' });
    });
  });

  if (btnVolver) {
    btnVolver.addEventListener('click', () => {
      sectionDetalle.style.display = 'none';
      sectionProductos.style.display = 'block';
      sectionProductos.scrollIntoView({ behavior: 'smooth' });
    });
  }

  if (cantInput) {
    cantInput.addEventListener('input', calcularTotal);
  }

  function calcularTotal() {
    const cantidad = parseInt(cantInput.value, 10) || 1;
    const total = cantidad * precioActual;
    totalPagar.innerText = `$${total.toLocaleString('es-CO')} COP`;
  }

  if (formCheckout) {
    formCheckout.addEventListener('submit', (e) => {
      e.preventDefault();

      const nombreCliente = document.getElementById('cliente-nombre').value.trim();
      const cantidad = parseInt(cantInput.value, 10) || 1;
      const modalidad = document.getElementById('select-modalidad').value;
      const direccion = document.getElementById('cliente-direccion').value.trim();
      const total = (cantidad * precioActual).toLocaleString('es-CO');

      const mensaje = [
        `Hola *Extintores Warriors*, quiero realizar el siguiente pedido:`,
        `• *Producto:* ${nombreActual}`,
        `• *Cantidad:* ${cantidad}`,
        `• *Total estimado:* $${total} COP`,
        `• *Nombre:* ${nombreCliente}`,
        `• *Modalidad:* ${modalidad}`,
        `• *Dirección / Sede:* ${direccion}`
      ].join('\n');

      const url = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(mensaje)}`;
      window.open(url, '_blank', 'noopener,noreferrer');
    });
  }
});
