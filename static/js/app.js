document.addEventListener("DOMContentLoaded", () => {
  const today = new Date().toISOString().split("T")[0];
  document.querySelectorAll('input[type="date"]').forEach((input) => {
    if (!input.min) input.min = today;
  });

  const form = document.querySelector(".booking-total-source");
  if (!form) return;

  const checkIn = form.querySelector('input[name="check_in"]');
  const checkOut = form.querySelector('input[name="check_out"]');
  const preview = document.getElementById("bookingTotalPreview");
  const nightly = Number(form.dataset.nightly || 0);
  const tax = Number(form.dataset.tax || 0);
  const service = Number(form.dataset.service || 0);

  function updateTotal() {
    if (!checkIn.value || !checkOut.value) return;
    const start = new Date(checkIn.value);
    const end = new Date(checkOut.value);
    const nights = Math.round((end - start) / 86400000);
    if (nights <= 0) {
      preview.querySelector("strong").textContent = "Choose valid dates";
      return;
    }
    const subtotal = nightly * nights;
    const total = subtotal + subtotal * (tax / 100) + subtotal * (service / 100);
    preview.querySelector("strong").textContent = `$${total.toFixed(2)} for ${nights} night${nights > 1 ? "s" : ""}`;
  }

  checkIn.addEventListener("change", updateTotal);
  checkOut.addEventListener("change", updateTotal);
  updateTotal();
});
