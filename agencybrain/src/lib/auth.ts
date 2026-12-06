import { betterAuth } from "better-auth";
import { prismaAdapter } from "better-auth/adapters/prisma";
import { nextCookies } from "better-auth/next-js";
import { db } from "@/lib/db";
import { env } from "@/lib/env";
import { sendEmail } from "@/lib/email";

const google =
  env.has.google && env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET
    ? {
        google: {
          clientId: env.GOOGLE_CLIENT_ID,
          clientSecret: env.GOOGLE_CLIENT_SECRET,
          // Needed so the Drive connector gets a refresh token and can sync from cron.
          accessType: "offline" as const,
          prompt: "select_account consent" as const,
        },
      }
    : {};

export const auth = betterAuth({
  appName: "AgencyBrain",
  baseURL: env.APP_URL,
  secret: env.BETTER_AUTH_SECRET,
  database: prismaAdapter(db, { provider: "postgresql" }),
  emailAndPassword: {
    enabled: true,
    minPasswordLength: 8,
    sendResetPassword: async ({ user, url }) => {
      // Not awaited: response time must not reveal whether the account exists.
      void sendEmail({
        to: user.email,
        subject: "Reset your AgencyBrain password",
        text: `Use this link to choose a new password:\n\n${url}\n\nIf you did not ask for this, ignore this email.`,
      });
    },
  },
  // Drive refresh tokens grant read access to a user's files: store them encrypted.
  account: { encryptOAuthTokens: true },
  socialProviders: google,
  user: {
    additionalFields: {
      // The one field the app keys premium access off (set by the Stripe webhook).
      premiumUntil: { type: "date", required: false, input: false },
    },
  },
  plugins: [nextCookies()],
});
