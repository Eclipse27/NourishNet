'use client';
// Camera QR scanning with jsQR, plus manual entry for devices without a camera
// (or when camera permission is denied). Calls onCode with the decoded text.
import jsQR from 'jsqr';
import { useEffect, useRef, useState } from 'react';

export function QrScanner({ onCode, expectedPrefix = 'NNSHIP:', manualLabel = 'Hand-off code' }:
  { onCode: (text: string) => void; expectedPrefix?: string; manualLabel?: string }) {
  const video = useRef<HTMLVideoElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [on, setOn] = useState(false);
  const [msg, setMsg] = useState('');
  const [manual, setManual] = useState('');

  useEffect(() => {
    if (!on) return;
    let stream: MediaStream | null = null;
    let raf = 0;
    let stopped = false;
    (async () => {
      try {
        if (!navigator.mediaDevices?.getUserMedia) throw new Error('no camera API');
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
        if (!video.current) return;
        video.current.srcObject = stream;
        await video.current.play();
        setMsg('Point the camera at the shipment label.');
        const tick = () => {
          if (stopped || !video.current || !canvas.current) return;
          const v = video.current, c = canvas.current;
          if (v.readyState === v.HAVE_ENOUGH_DATA) {
            c.width = v.videoWidth; c.height = v.videoHeight;
            const ctx = c.getContext('2d', { willReadFrequently: true })!;
            ctx.drawImage(v, 0, 0, c.width, c.height);
            const img = ctx.getImageData(0, 0, c.width, c.height);
            const code = jsQR(img.data, img.width, img.height, { inversionAttempts: 'dontInvert' });
            if (code?.data) {
              if (code.data.startsWith(expectedPrefix)) { setOn(false); onCode(code.data); return; }
              setMsg('That code is not a NourishNet shipment label.');
            }
          }
          raf = requestAnimationFrame(tick);
        };
        tick();
      } catch {
        setMsg('Camera unavailable or permission denied. Type the code below instead.');
        setOn(false);
      }
    })();
    return () => { stopped = true; cancelAnimationFrame(raf); stream?.getTracks().forEach((t) => t.stop()); };
  }, [on, onCode, expectedPrefix]);

  return (
    <div className="flex flex-col gap-3">
      {on ? (
        <div className="relative bg-ink">
          <video ref={video} className="w-full" muted playsInline aria-label="Camera preview" />
          <canvas ref={canvas} className="hidden" />
          <button className="btn btn-line absolute top-2 right-2" onClick={() => setOn(false)}>Stop camera</button>
        </div>
      ) : (
        <button className="btn btn-ink w-full" onClick={() => { setMsg(''); setOn(true); }}>Scan QR with camera</button>
      )}
      {msg && <p className="cap" role="status">{msg}</p>}
      <form className="field flex gap-2 items-end" onSubmit={(e) => { e.preventDefault(); if (manual.trim()) onCode(manual.trim()); }}>
        <div className="flex-1">
          <label htmlFor="manual-code">{manualLabel}</label>
          <input id="manual-code" value={manual} onChange={(e) => setManual(e.target.value)} autoComplete="off"
            placeholder="NNSHIP:R1-S001:… or token" />
        </div>
        <button className="btn btn-line" type="submit">Submit</button>
      </form>
    </div>
  );
}
