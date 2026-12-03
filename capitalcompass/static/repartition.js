document.addEventListener("DOMContentLoaded", () => {
    const bouton = document.getElementById("bouton-graphique");
    const zone = document.getElementById("zone-graphique");
    const source = document.getElementById("donnees-repartition");
    if (!bouton || !zone || !source) return;

    const categories = JSON.parse(source.textContent);
    const euro = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
    const cle = "graphique-repartition:" + window.location.pathname;
    let graphique = null;

    function creerGraphique() {
        if (graphique || typeof Chart === "undefined") return;
        graphique = new Chart(document.getElementById("canevas-repartition"), {
            type: "doughnut",
            data: {
                labels: categories.map((c) => c.nom),
                datasets: [{
                    data: categories.map((c) => c.mensuel),
                    backgroundColor: categories.map((c) => c.couleur),
                    borderColor: "#ffffff",
                    borderWidth: 2,
                }],
            },
            options: {
                maintainAspectRatio: false,
                cutout: "62%",
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (contexte) => {
                                const c = categories[contexte.dataIndex];
                                const part = c.part.toFixed(1).replace(".", ",");
                                return " " + euro.format(c.mensuel) + " par mois (" + part + " %)";
                            },
                        },
                    },
                },
            },
        });
    }

    function afficher(visible) {
        zone.hidden = !visible;
        bouton.textContent = visible ? "Masquer le graphique" : "Afficher le graphique";
        bouton.setAttribute("aria-expanded", String(visible));
        if (visible) creerGraphique();
        try { localStorage.setItem(cle, visible ? "1" : "0"); } catch (e) { /* stockage indisponible */ }
    }

    bouton.addEventListener("click", () => afficher(zone.hidden));

    let memorise = false;
    try { memorise = localStorage.getItem(cle) === "1"; } catch (e) { /* stockage indisponible */ }
    if (memorise) afficher(true);
});