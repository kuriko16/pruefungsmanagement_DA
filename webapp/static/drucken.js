// Der Browser zeigt den Druckdialog. Die Person am Rechner bestätigt den Druck.
const formular = document.getElementById("dokumente");
const druckstatus = document.getElementById("druckstatus");
const knoepfe = formular.querySelectorAll("[data-drucken]");
let vorschau;

function drucken(event) {
  const parameter = new URLSearchParams(new FormData(formular));
  parameter.set("ausgabe", event.currentTarget.dataset.drucken);
  knoepfe.forEach(knopf => knopf.disabled = true);
  druckstatus.textContent = "PDF wird zum Drucken vorbereitet …";

  // Das PDF bis zum nächsten Auftrag behalten, damit der Dialog es laden kann.
  vorschau?.remove();
  const rahmen = document.createElement("iframe");
  vorschau = rahmen;
  rahmen.title = "Druckansicht";
  rahmen.tabIndex = -1;
  rahmen.style.cssText = "position:fixed;left:-10000px;top:0;width:1px;height:1px;border:0";
  const hinweis = "Bitte „PDF öffnen“ wählen und mit Strg+P drucken.";
  function fertig(text) {
    clearTimeout(zeitlimit);
    knoepfe.forEach(knopf => knopf.disabled = false);
    druckstatus.textContent = text;
  }
  const zeitlimit = setTimeout(() => {
    rahmen.remove();
    fertig(hinweis);
  }, 65000);
  rahmen.onload = () => {
    if (!rahmen.isConnected) return;
    try {
      // Bei einer ungültigen Auswahl leitet Flask zur Seite mit der Fehlermeldung um.
      const dokument = rahmen.contentDocument;
      if (dokument?.contentType !== "application/pdf") {
        fertig(dokument?.querySelector(".meldung.fehler")?.textContent || hinweis);
        return;
      }
      rahmen.contentWindow.print();
      fertig("");
    } catch {
      fertig(hinweis);
    }
  };
  rahmen.src = formular.action + "?" + parameter;
  document.body.append(rahmen);
}

if (navigator.pdfViewerEnabled !== false) {
  for (const knopf of knoepfe) {
    knopf.hidden = false;
    knopf.addEventListener("click", drucken);
  }
}
