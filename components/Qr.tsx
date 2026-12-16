'use client';
import QRCode from 'qrcode';
import { useEffect, useRef } from 'react';

/** Real, scannable QR code rendered to a canvas. */
export function Qr({ text, size = 180, label }: { text: string; size?: number; label: string }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    if (ref.current) QRCode.toCanvas(ref.current, text, { width: size, margin: 1, color: { dark: '#111418', light: '#FFFFFF' } });
  }, [text, size]);
  return <canvas ref={ref} width={size} height={size} role="img" aria-label={label} />;
}
