import { Resend } from "resend";
import { env } from "@/lib/env";

type Mail = { to: string; subject: string; text: string };

// Transactional email through Resend. With no Resend config the feature
// degrades: in development the message is printed to the server log so the
// flow stays testable; in production nothing is logged (links are secrets)
// and the caller is told the mail was not sent.
export async function sendEmail(mail: Mail): Promise<boolean> {
  if (env.has.resend) {
    const resend = new Resend(env.RESEND_API_KEY);
    const { error } = await resend.emails.send({
      from: env.EMAIL_FROM as string,
      to: mail.to,
      subject: mail.subject,
      text: mail.text,
    });
    if (error) {
      console.error("[email] Resend rejected the message:", error.message);
      return false;
    }
    return true;
  }
  if (!env.isProd) {
    console.log(`[email:dev] to=${mail.to} subject="${mail.subject}"\n${mail.text}`);
    return true;
  }
  console.error("[email] RESEND_API_KEY / EMAIL_FROM not set; email not sent.");
  return false;
}
