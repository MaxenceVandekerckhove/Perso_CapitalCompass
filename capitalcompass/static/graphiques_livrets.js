document.addEventListener("DOMContentLoaded", () => {
    const bouton = document.getElementById("bouton-graphiques");
    const zone = document.getElementById("zone-graphiques");
    const source = document.getElementById("donnees-livrets");
    if (!bouton || !zone || !source) return;

    const livrets = JSON.parse(source.textContent);
    const euro = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
    const pourcent = new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 1 });
    const cle = "graphiques-livrets";
    let crees = false;

    function creerGraphiques() {
        if (crees || typeof Chart === "undefined") return;
        crees = true;

        const noms = livrets.map((l) => l.nom);
        const couleurs = livrets.map((l) => l.couleur);

        // Le graphique horizontal grandit avec le nombre de livrets
        document.getElementById("bloc-completion").style.height =
            Math.max(240, livrets.length * 44 + 80) + "px";

        new Chart(document.getElementById("canevas-rendement"), {
            type: "bar",
            data: {
                labels: noms,
                datasets: [{
                    data: livrets.map((l) => l.benefices),
                    backgroundColor: couleurs,
                    borderRadius: 6,
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: { callbacks: { label: (c) => " " + euro.format(c.parsed.y) } },
                },
                scales: { y: { ticks: { callback: (v) => euro.format(v) } } },
            },
        });

        new Chart(document.getElementById("canevas-completion"), {
            type: "bar",
            data: {
                labels: noms,
                datasets: [{
                    data: livrets.map((l) => l.taux_completion),
                    backgroundColor: couleurs,
                    borderRadius: 6,
                }],
            },
            options: {
                indexAxis: "y",
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (c) => {
                                const l = livrets[c.dataIndex];
                                return " " + pourcent.format(l.taux_completion) + " % ("
                                    + euro.format(l.montant_actuel) + " sur "
                                    + euro.format(l.montant_maximum) + ")";
                            },
                        },
                    },
                },
                scales: { x: { min: 0, suggestedMax: 100, ticks: { callback: (v) => v + " %" } } },
            },
        });
    }

    function afficher(visible) {
        zone.hidden = !visible;
        bouton.textContent = visible ? "Masquer les graphiques" : "Afficher les graphiques";
        bouton.setAttribute("aria-expanded", String(visible));
        if (visible) creerGraphiques();
        try { localStorage.setItem(cle, visible ? "1" : "0"); } catch (e) { /* stockage indisponible */ }
    }

    bouton.addEventListener("click", () => afficher(zone.hidden));

    let memorise = false;
    try { memorise = localStorage.getItem(cle) === "1"; } catch (e) { /* stockage indisponible */ }
    if (memorise) afficher(true);
});