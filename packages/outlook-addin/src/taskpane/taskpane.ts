import { fetchSignature } from "../api/nexo-client";

/* global Office, document */

interface SignatureOption {
  name: string;
  html: string;
  signatureId: string;
}

let selectedSignature: SignatureOption | null = null;

Office.onReady(async () => {
  await loadSignatures();
  setupApplyButton();
});

async function loadSignatures(): Promise<void> {
  const loadingEl = document.getElementById("loading");
  const listEl = document.getElementById("signature-list");

  if (!loadingEl || !listEl) return;

  try {
    // Load signatures for both internal and external
    const [externalSig, internalSig] = await Promise.all([
      fetchSignature("external", "new"),
      fetchSignature("internal", "new"),
    ]);

    loadingEl.style.display = "none";

    const signatures: SignatureOption[] = [];

    if (externalSig) {
      signatures.push({
        name: "Extern",
        html: externalSig.html,
        signatureId: externalSig.signature_id,
      });
    }

    if (internalSig && internalSig.signature_id !== externalSig?.signature_id) {
      signatures.push({
        name: "Intern",
        html: internalSig.html,
        signatureId: internalSig.signature_id,
      });
    }

    if (signatures.length === 0) {
      listEl.innerHTML = '<p style="color:#94a3b8;text-align:center;padding:20px;">Keine Signaturen konfiguriert.</p>';
      return;
    }

    for (const sig of signatures) {
      const card = document.createElement("div");
      card.className = "signature-card";
      card.innerHTML = `
        <h3>${sig.name}</h3>
        <div class="signature-preview">${sig.html}</div>
      `;
      card.addEventListener("click", () => {
        // Remove active from all cards
        document.querySelectorAll(".signature-card").forEach((c) => c.classList.remove("active"));
        card.classList.add("active");
        selectedSignature = sig;
        const btn = document.getElementById("apply-btn") as HTMLButtonElement;
        if (btn) btn.disabled = false;
      });
      listEl.appendChild(card);
    }

    // Auto-select first
    if (signatures.length > 0) {
      const firstCard = listEl.querySelector(".signature-card") as HTMLElement;
      if (firstCard) firstCard.click();
    }
  } catch (error) {
    loadingEl.style.display = "none";
    listEl.innerHTML = '<p style="color:#991b1b;text-align:center;padding:20px;">Fehler beim Laden der Signaturen.</p>';
    console.error("NEXO: Failed to load signatures:", error);
  }
}

function setupApplyButton(): void {
  const btn = document.getElementById("apply-btn");
  if (!btn) return;

  btn.addEventListener("click", async () => {
    if (!selectedSignature) return;

    const statusEl = document.getElementById("status");
    const item = Office.context.mailbox.item;
    if (!item) return;

    try {
      if (item.itemType === Office.MailboxEnums.ItemType.Message) {
        const msgItem = item as Office.MessageCompose;
        if (msgItem.body.setSignatureAsync) {
          await new Promise<void>((resolve, reject) => {
            msgItem.body.setSignatureAsync(
              selectedSignature!.html,
              { coercionType: Office.CoercionType.Html },
              (result: Office.AsyncResult<void>) => {
                if (result.status === Office.AsyncResultStatus.Failed) {
                  reject(new Error(result.error?.message));
                } else {
                  resolve();
                }
              }
            );
          });
        }
      }

      if (statusEl) {
        statusEl.className = "status success";
        statusEl.textContent = "Signatur angewendet!";
        setTimeout(() => { statusEl.className = "status"; }, 3000);
      }
    } catch (error) {
      if (statusEl) {
        statusEl.className = "status error";
        statusEl.textContent = "Fehler beim Anwenden der Signatur.";
      }
      console.error("NEXO: Failed to apply signature:", error);
    }
  });
}
