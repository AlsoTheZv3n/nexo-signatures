import { fetchSignature } from "../api/nexo-client";

/* global Office */

/**
 * Event handler for OnNewMessageCompose and OnNewAppointmentOrganizer.
 * Fetches the user's signature from NEXO backend and sets it via Office.js.
 */
async function checkSignature(event: Office.AddinCommands.Event): Promise<void> {
  try {
    const signatureData = await fetchSignature("external", "new");

    if (!signatureData || !signatureData.html) {
      event.completed();
      return;
    }

    const item = Office.context.mailbox.item;
    if (!item) {
      event.completed();
      return;
    }

    // Use setSignatureAsync for messages (available in Mailbox 1.10+)
    if (item.itemType === Office.MailboxEnums.ItemType.Message) {
      await setMessageSignature(item, signatureData.html);
    } else if (item.itemType === Office.MailboxEnums.ItemType.Appointment) {
      // OWA workaround: Appointments don't support setSignatureAsync
      // Use body.setAsync to append signature
      await setAppointmentSignature(item, signatureData.html);
    }
  } catch (error) {
    console.error("NEXO: Failed to set signature:", error);
  }

  event.completed();
}

/**
 * Set signature on a message compose item.
 */
function setMessageSignature(
  item: Office.MessageCompose,
  html: string
): Promise<void> {
  return new Promise((resolve, reject) => {
    if (item.body.setSignatureAsync) {
      item.body.setSignatureAsync(
        html,
        { coercionType: Office.CoercionType.Html },
        (result: Office.AsyncResult<void>) => {
          if (result.status === Office.AsyncResultStatus.Failed) {
            console.error("NEXO: setSignatureAsync failed:", result.error?.message);
            reject(new Error(result.error?.message));
          } else {
            resolve();
          }
        }
      );
    } else {
      // Fallback: prepend to body
      item.body.prependAsync(
        html,
        { coercionType: Office.CoercionType.Html },
        (result: Office.AsyncResult<string>) => {
          if (result.status === Office.AsyncResultStatus.Failed) {
            reject(new Error(result.error?.message));
          } else {
            resolve();
          }
        }
      );
    }
  });
}

/**
 * Set signature on an appointment compose item (OWA workaround).
 */
function setAppointmentSignature(
  item: Office.AppointmentCompose,
  html: string
): Promise<void> {
  return new Promise((resolve, reject) => {
    item.body.setAsync(
      html,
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

// Register the event handlers with Office
Office.actions.associate("checkSignature", checkSignature);
