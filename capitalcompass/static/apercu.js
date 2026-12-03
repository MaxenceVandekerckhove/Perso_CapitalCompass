document.addEventListener("DOMContentLoaded", () => {
    const montant = document.getElementById("montant");
    const periodicite = document.getElementById("periodicite");
    const apercu = document.getElementById("apercu");
    if (!montant || !periodicite || !apercu) return;

    const format = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });

    function mettreAJour() {
        const valeur = parseFloat(montant.value);
        if (isNaN(valeur)) {
            apercu.textContent = "";
        } else if (periodicite.value === "annuel") {
            apercu.textContent = "Soit " + format.format(valeur / 12) + " par mois";
        } else {
            apercu.textContent = "Soit " + format.format(valeur * 12) + " par an";
        }
    }

    montant.addEventListener("input", mettreAJour);
    periodicite.addEventListener("change", mettreAJour);
    mettreAJour();
});