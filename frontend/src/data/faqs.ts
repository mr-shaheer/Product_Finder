export interface FaqItem {
  id: string;
  question: string;
  answer: string;
}

export const FAQS: FaqItem[] = [
  {
    id: "what-is-product-finder",
    question: "What is Product Finder?",
    answer:
      "Product Finder is a free AI shopping assistant that discovers products across top multiple marketplaces, ranks relevant results and simplifies product comparisons.",
  },
  {
    id: "how-does-the-match-score-work",
    question: "How does the match score work?",
    answer:
      "Each product is evaluated based on relevance to your request, price, customer ratings and reviews. The transparent scoring system shows how well each product matches your needs and why it rank that product.",
  },
  {
    id: "does-product-finder-sell-products",
    question: "Does Product Finder sell products?",
    answer:
      "No. Product Finder helps you discover and compare products, then sends you to the retailer's website to complete your purchase.",
  },
  {
    id: "do-i-need-an-account",
    question: "Do I need an account?",
    answer:
      "No account is required. You add your own API keys in the app, they are used only for your own requests, and they are never stored on the server.",
  },
  {
    id: "is-product-finder-free",
    question: "Is Product Finder free?",
    answer:
      "Yes, Product Finder itself is free. You use your own AI provider key, and some providers offer a free tier, so any cost depends on that provider's pricing.",
  },
  {
    id: "which-ai-providers",
    question: "Which AI providers can I use?",
    answer:
      "Google Gemini, OpenAI, Anthropic, Groq, OpenRouter, Mistral, DeepSeek and Together AI, plus any OpenAI-compatible endpoint.",
  },
  {
    id: "where-do-products-come-from",
    question: "Where do the products and prices come from?",
    answer:
      "Live listings come from Google Shopping through SerpApi, using your own SerpApi key. Without that key, Product Finder shows clearly labelled sample results so you can still try the full flow.",
  },
  {
    id: "are-prices-up-to-date",
    question: "Are the prices up to date?",
    answer:
      "Prices are taken at the moment of your search and can change. Always confirm the final price and availability on the retailer's page.",
  },
];

/** FAQPage structured data, generated from the same source as the visible copy. */
export const faqJsonLd = {
  "@context": "https://schema.org",
  "@type": "FAQPage",
  mainEntity: FAQS.map((faq) => ({
    "@type": "Question",
    name: faq.question,
    acceptedAnswer: {
      "@type": "Answer",
      text: faq.answer,
    },
  })),
};
