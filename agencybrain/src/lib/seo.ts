// Content for the five search-intent pages at /guides/[slug]. Every claim is
// about what AgencyBrain does today. Nothing here quotes a competitor's price
// or contract terms, because we have not verified them.

export type Guide = {
  slug: string;
  metaTitle: string;
  description: string;
  h1: string;
  intro: string;
  sections: { h: string; body: string[] }[];
  faq: { q: string; a: string }[];
};

const LIMITS =
  "Limits today: uploads up to 200 KB of plain text, 100,000 characters indexed per document, 50 files per Drive folder, top level of the folder only.";

export const GUIDES: Guide[] = [
  {
    slug: "glean-alternative-for-small-teams",
    metaTitle: "Glean alternative for small teams",
    description:
      "A self-serve alternative to enterprise work search for 10 to 80 person agencies: one workspace per client, cited answers, no sales call.",
    h1: "A Glean alternative for small agency teams",
    intro:
      "Glean is an enterprise work-search platform built for company-wide rollouts. If you run a 10 to 80 person agency and your daily question is \"what did we promise this client?\", you may want something narrower that you can start without a sales process. That is AgencyBrain.",
    sections: [
      {
        h: "What a small agency needs from work search",
        body: [
          "Agencies do not need to search the whole company. They need an answer about one client: the scope you agreed, where the final files are, what is due and when.",
          "That answer has to stay inside that client's boundary. A pitch deck or budget for one brand should never appear in a question about another.",
        ],
      },
      {
        h: "How AgencyBrain is built for that",
        body: [
          "Every client is its own sealed workspace. Questions only search that client's sources.",
          "Answers are sorted into promises, assets and deadlines, and each line links to the note or document it came from. A line with no source is dropped.",
          "You sign up, add a client, add a document and ask. No call, no setup project.",
        ],
      },
      {
        h: "What an enterprise platform does that we do not",
        body: [
          "Enterprise platforms connect to a long list of company systems and serve very large organisations. AgencyBrain today reads pasted notes, uploaded text files and Google Drive folders. It has no SSO, no admin console and no company-wide search.",
          "If you need those, an enterprise product is the better fit.",
        ],
      },
      {
        h: "About pricing",
        body: [
          "We have not verified current Glean pricing or contract terms, so we do not quote them. Ask them for a quote and compare it with ours: the free plan covers search and a few cited answers a month, and premium is one plan, billed monthly, with the price shown on the premium page.",
        ],
      },
    ],
    faq: [
      { q: "Is AgencyBrain a Glean clone?", a: "No. It does one job for agencies: answer questions about a single client from that client's own sources." },
      { q: "Do I need a sales call?", a: "No. Sign up, add a client and ask. Upgrading is card checkout, and you cancel in the billing portal." },
      { q: "Can I try it free?", a: "Yes. Searching and reading the matching passages is free, and every account gets a few cited AI answers each month." },
      { q: "Could this replace enterprise search at a large company?", a: "No. It is built for small agency teams and has no SSO, admin console or broad connector catalogue." },
    ],
  },
  {
    slug: "ai-search-across-gmail-and-google-drive",
    metaTitle: "AI search across Gmail and Google Drive",
    description:
      "Search your client documents in Google Drive with cited AI answers. Drive sync works today; Gmail is not connected yet, and here is how to use email now.",
    h1: "AI search across Google Drive, and what to do about Gmail",
    intro:
      "AgencyBrain connects to Google Drive today. It does not have a Gmail connector yet. This page says exactly what works so you can decide before you sign up.",
    sections: [
      {
        h: "Google Drive: works today",
        body: [
          "Connect your Google account with read-only Drive access, then paste a folder link for a client. Google Docs, Sheets, Slides and plain text files in that folder are indexed, and the folder refreshes daily or when you press Sync now.",
          LIMITS,
        ],
      },
      {
        h: "Gmail: not connected yet",
        body: [
          "There is no Gmail connector today. To get an email thread into a client's workspace, paste it as a note or save it as a text or HTML file and upload it. Search and cited answers then treat it like any other source.",
        ],
      },
      {
        h: "What you can ask",
        body: [
          "What did we promise Northwind for the spring launch? Where is the approved logo pack? When is the next deadline? Answers cite the document each line came from, so you can open the original.",
        ],
      },
      {
        h: "Access and privacy basics",
        body: [
          "Drive access is read-only. The sign-in tokens are stored encrypted. Each client is isolated: a question about one client never searches another client's documents.",
        ],
      },
    ],
    faq: [
      { q: "Does AgencyBrain read my Gmail?", a: "No. There is no Gmail connector today, so nothing from Gmail is read unless you paste or upload it yourself." },
      { q: "Can it change my Drive files?", a: "No. It asks for read-only Drive access." },
      { q: "Does it search subfolders?", a: "Not yet. Only the top level of the folder you connect is indexed." },
      { q: "Which Drive file types work?", a: "Google Docs, Sheets and Slides, plus plain text, Markdown, CSV, JSON and HTML files. PDFs and images are skipped." },
    ],
  },
  {
    slug: "work-ai-without-enterprise-contract",
    metaTitle: "Work AI without an enterprise contract",
    description:
      "Start with work AI for your agency in minutes: card checkout, monthly billing, cancel in the portal. No contract, no sales call, no SSO project.",
    h1: "Work AI without an enterprise contract",
    intro:
      "Plenty of teams want an AI that answers from their own documents but do not want a procurement process to get it. AgencyBrain is self-serve from the first click.",
    sections: [
      {
        h: "What no contract means here",
        body: [
          "Creating an account is free. Premium is one plan, billed monthly by card through Stripe. You manage the card, see invoices and cancel yourself in the billing portal. There is no annual commitment and no minimum number of seats.",
        ],
      },
      {
        h: "Your first two minutes",
        body: [
          "Sign up with email or Google. Name your first client. Paste a note or upload a file, or connect a Drive folder. Ask a question and read the answer with its sources.",
        ],
      },
      {
        h: "What you give up",
        body: [
          "No SSO, no admin console, no shared team workspace yet: one account owns its clients. Connectors today are Google Drive, pasted notes and uploaded text files. Slack, Notion, Figma and Gmail connectors are not built.",
        ],
      },
      {
        h: "Who it suits",
        body: [
          "Agencies and studios of roughly 10 to 80 people who keep client notes and files across tools and want a fast answer without a rollout.",
        ],
      },
    ],
    faq: [
      { q: "What happens if I cancel?", a: "You keep access until the end of the period you paid for. The free plan stays available." },
      { q: "Is there a seat minimum?", a: "No. The plan is per account." },
      { q: "Do you offer annual billing?", a: "Not at the moment. Premium is monthly." },
      { q: "Can my whole team share one workspace?", a: "Not yet. Each account owns its clients." },
    ],
  },
  {
    slug: "self-serve-enterprise-search-tool",
    metaTitle: "Self-serve enterprise search tool",
    description:
      "Search and cited answers over your client documents without procurement. Per-client isolation, free search, one monthly plan for AI answers.",
    h1: "A self-serve search tool for client work",
    intro:
      "Enterprise search usually arrives with procurement, security reviews and a rollout. If the thing you need is search and answers over your own client documents, you can skip that and start today.",
    sections: [
      {
        h: "Search is free, answers are the product",
        body: [
          "Ask a question and you always get the matching passages from that client's sources, with their titles. That reading experience is free. The cited answer, which sorts the passages into promises, assets and deadlines, uses an AI model: every account gets a few each month and premium removes the limit.",
        ],
      },
      {
        h: "How the answer stays grounded",
        body: [
          "The model only sees the best-matching passages from one client. It must cite a source for every line, and any line without a valid citation is discarded before you see it. If the sources do not answer the question, you get no answer rather than a guess.",
        ],
      },
      {
        h: "Isolation by client",
        body: [
          "Every search is filtered by client and owner in the same database query, not afterwards in the interface. One client's documents cannot appear in another client's answers.",
        ],
      },
      {
        h: "Limits to know about",
        body: [LIMITS, "Search is keyword-based with stemming, so very different wording from the document can miss. Semantic search is not built yet."],
      },
    ],
    faq: [
      { q: "Is it really self-serve?", a: "Yes: sign up, add a client, add sources, ask. Billing is card checkout." },
      { q: "How is the data kept apart between clients?", a: "Each query is scoped to one client and its owner inside the database query." },
      { q: "Does it use semantic search?", a: "Not yet. It uses full-text keyword search with stemming." },
      { q: "What if the answer is wrong?", a: "Every line links to its source so you can check it. Treat answers as a fast pointer to the document, not a replacement for it." },
    ],
  },
  {
    slug: "chatgpt-for-company-documents-small-business",
    metaTitle: "ChatGPT for company documents, for small business",
    description:
      "An answer bot for your own client documents: cited lines, per-client isolation and a free tier. What it does, how it differs from a general chatbot.",
    h1: "A ChatGPT-style answer bot for your company documents",
    intro:
      "A general chatbot does not know your clients. You can paste documents into it, but nothing keeps one client's material apart from another's, and nothing shows where an answer came from. AgencyBrain is built around those two things.",
    sections: [
      {
        h: "What it is, and is not",
        body: [
          "AgencyBrain is not a general chatbot. It answers questions about one client at a time, from the notes, files and Drive documents you added for that client. It uses an AI model only for the final answer step.",
        ],
      },
      {
        h: "What the model is shown",
        body: [
          "Only the passages that match your question, from that one client. Every line in the answer must cite a source, and lines without a valid source are removed.",
        ],
      },
      {
        h: "Getting your documents in",
        body: [
          "Paste text, upload a text, Markdown, CSV, JSON or HTML file, or connect a Google Drive folder. PDFs are not indexed yet.",
        ],
      },
      {
        h: "Cost",
        body: [
          "Searching and reading passages is free. Each account gets a few cited AI answers a month. Premium is a single monthly plan with no limit on answers.",
        ],
      },
    ],
    faq: [
      { q: "Can I ask it anything?", a: "It answers from the sources you added. If they do not cover the question, it says so." },
      { q: "Does it work for non-technical staff?", a: "Yes. There is nothing to configure beyond adding a client and a document." },
      { q: "Is it only for agencies?", a: "It is designed for agencies that work across many client workspaces, but anyone with per-client or per-project documents can use it." },
      { q: "Can it read PDFs?", a: "Not yet. Copy the text into a note or export the document as text." },
    ],
  },
];

export const guideBySlug = (slug: string) => GUIDES.find((g) => g.slug === slug);
