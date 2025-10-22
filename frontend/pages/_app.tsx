// pages/_app.tsx
import type { AppProps } from "next/app";
import Head from "next/head";

// Import global Tailwind styles
import "../styles/globals.css";

export default function MyApp({ Component, pageProps }: AppProps) {
  return (
    <>
      <Head>
        <title>Délice’Go</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="theme-color" content="#27AE60" />
        <meta name="description" content="Délice’Go — menu, prévisions et commandes." />
      </Head>
      <Component {...pageProps} />
    </>
  );
}
