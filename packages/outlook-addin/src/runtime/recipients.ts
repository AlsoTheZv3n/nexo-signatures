import { fetchSignature } from "../api/nexo-client";

/* global Office */

/**
 * Determines if any of the recipients are external to the organization.
 * Uses the mailbox domain as a heuristic.
 */
function classifyRecipients(
  recipients: Office.EmailAddressDetails[],
  senderDomain: string
): "internal" | "external" | "mixed" {
  let hasInternal = false;
  let hasExternal = false;

  for (const recipient of recipients) {
    const recipientDomain = recipient.emailAddress.split("@")[1]?.toLowerCase() || "";
    if (recipientDomain === senderDomain) {
      hasInternal = true;
    } else {
      hasExternal = true;
    }
  }

  if (hasExternal) return "external";
  if (hasInternal) return "internal";
  return "external"; // Default to external if no recipients
}

/**
 * Event handler for OnMessageRecipientsChanged.
 * Re-evaluates the signature when recipients change (e.g., switching from
 * internal to external recipients should change the signature).
 */
async function onRecipientsChanged(event: Office.AddinCommands.Event): Promise<void> {
  try {
    const item = Office.context.mailbox.item;
    if (!item || item.itemType !== Office.MailboxEnums.ItemType.Message) {
      event.completed();
      return;
    }

    const messageItem = item as Office.MessageCompose;

    // Get sender domain from mailbox
    const senderEmail = Office.context.mailbox.userProfile.emailAddress;
    const senderDomain = senderEmail.split("@")[1]?.toLowerCase() || "";

    // Get all recipients (To + CC, skip BCC for privacy)
    const allRecipients = await getAllRecipients(messageItem);

    if (allRecipients.length === 0) {
      event.completed();
      return;
    }

    // Classify recipients
    const recipientType = classifyRecipients(allRecipients, senderDomain);

    // Fetch appropriate signature
    const signatureData = await fetchSignature(recipientType, "new");

    if (signatureData && signatureData.html) {
      await setSignature(messageItem, signatureData.html);
    }
  } catch (error) {
    console.error("NEXO: Failed to update signature on recipients change:", error);
  }

  event.completed();
}

/**
 * Get all To and CC recipients from the compose item.
 */
function getAllRecipients(item: Office.MessageCompose): Promise<Office.EmailAddressDetails[]> {
  return new Promise((resolve) => {
    const allRecipients: Office.EmailAddressDetails[] = [];

    item.to.getAsync((toResult: Office.AsyncResult<Office.EmailAddressDetails[]>) => {
      if (toResult.status === Office.AsyncResultStatus.Succeeded) {
        allRecipients.push(...toResult.value);
      }

      item.cc.getAsync((ccResult: Office.AsyncResult<Office.EmailAddressDetails[]>) => {
        if (ccResult.status === Office.AsyncResultStatus.Succeeded) {
          allRecipients.push(...ccResult.value);
        }
        resolve(allRecipients);
      });
    });
  });
}

/**
 * Set the signature on a message compose item.
 */
function setSignature(item: Office.MessageCompose, html: string): Promise<void> {
  return new Promise((resolve, reject) => {
    if (item.body.setSignatureAsync) {
      item.body.setSignatureAsync(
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
    } else {
      resolve();
    }
  });
}

// Register the event handler
Office.actions.associate("onRecipientsChanged", onRecipientsChanged);
