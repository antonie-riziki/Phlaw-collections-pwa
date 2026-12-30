import { useEffect, useState } from "react";
import { useRegisterSW } from "virtual:pwa-register/react";
import { local } from "../lib/api";

export default function Pwa() {
  const { needRefresh: [refresh, setRefresh], updateServiceWorker } = useRegisterSW();
  const [install, setInstall] = useState<any>(null);
  const [offline, setOffline] = useState(!navigator.onLine);

  useEffect(() => {
    const prompt = (e: Event) => { e.preventDefault(); if (!local.get("phlaw.noinstall", false)) setInstall(e); };
    const status = () => setOffline(!navigator.onLine);
    window.addEventListener("beforeinstallprompt", prompt);
    window.addEventListener("online", status);
    window.addEventListener("offline", status);
    return () => {
      window.removeEventListener("beforeinstallprompt", prompt);
      window.removeEventListener("online", status);
      window.removeEventListener("offline", status);
    };
  }, []);

  const bar = "no-print flex flex-wrap items-center justify-center gap-3 px-4 py-2 text-sm";
  return (
    <>
      {offline && <p role="status" className={`${bar} bg-tag text-ink`}>You are offline. Stock, prices and checkout need a connection.</p>}
      {refresh && (
        <div role="status" className={`${bar} bg-ink text-white`}>
          A new version is ready.
          <button className="font-semibold underline" onClick={() => updateServiceWorker(true)}>Update now</button>
          <button onClick={() => setRefresh(false)}>Later</button>
        </div>
      )}
      {install && (
        <div className={`${bar} bg-white`}>
          Add Phlaw to your home screen for quicker shopping.
          <button className="btn-red btn-sm" onClick={async () => { await install.prompt(); setInstall(null); }}>Install app</button>
          <button className="underline" onClick={() => { local.set("phlaw.noinstall", true); setInstall(null); }}>Not now</button>
        </div>
      )}
    </>
  );
}
