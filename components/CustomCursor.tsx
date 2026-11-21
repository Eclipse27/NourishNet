'use client';

import React, { useEffect, useRef, useState } from 'react';

/**
 * Subtle Crimson Cursor Glow for Desktop
 * Preserves native system cursor, zero interference with selection or clicks.
 * Respects prefers-reduced-motion and touch device constraints.
 */
export const CustomCursor: React.FC = () => {
  const dotRef = useRef<HTMLDivElement>(null);
  const trailRef = useRef<HTMLDivElement>(null);
  const [enabled, setEnabled] = useState(false);

  useEffect(() => {
    // 1. Check constraints: touch devices and prefers-reduced-motion
    if (typeof window === 'undefined') return;
    const isTouch = window.matchMedia('(hover: none)').matches;
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (isTouch || prefersReducedMotion) {
      return;
    }

    setEnabled(true);

    let mouseX = -100;
    let mouseY = -100;
    let trailX = -100;
    let trailY = -100;
    let isHoveringInteractive = false;
    let rafId: number;

    const handlePointerMove = (e: PointerEvent) => {
      mouseX = e.clientX;
      mouseY = e.clientY;

      // Check if hovering over a clickable element
      const target = e.target as HTMLElement | null;
      if (target) {
        isHoveringInteractive = Boolean(
          target.closest('button, a, input, select, textarea, [role="button"], .clickable-card')
        );
      }
    };

    const render = () => {
      if (dotRef.current && trailRef.current) {
        // Dot moves instantly
        dotRef.current.style.transform = `translate3d(${mouseX}px, ${mouseY}px, 0) translate(-50%, -50%)`;

        // Trail follows smoothly with subtle damping
        trailX += (mouseX - trailX) * 0.25;
        trailY += (mouseY - trailY) * 0.25;
        trailRef.current.style.transform = `translate3d(${trailX}px, ${trailY}px, 0) translate(-50%, -50%)`;

        if (isHoveringInteractive) {
          dotRef.current.style.opacity = '1';
          dotRef.current.style.transform += ' scale(1.3)';
          trailRef.current.style.opacity = '0.6';
          trailRef.current.style.transform += ' scale(1.4)';
        } else {
          dotRef.current.style.opacity = '0.8';
          trailRef.current.style.opacity = '0.3';
        }
      }
      rafId = requestAnimationFrame(render);
    };

    window.addEventListener('pointermove', handlePointerMove, { passive: true });
    rafId = requestAnimationFrame(render);

    return () => {
      window.removeEventListener('pointermove', handlePointerMove);
      cancelAnimationFrame(rafId);
    };
  }, []);

  if (!enabled) return null;

  return (
    <div className="fixed inset-0 pointer-events-none z-[9999] overflow-hidden" aria-hidden="true">
      {/* Outer subtle fading crimson halo */}
      <div
        ref={trailRef}
        className="absolute top-0 left-0 w-8 h-8 rounded-full transition-transform duration-75 ease-out"
        style={{
          background: 'radial-gradient(circle, rgba(227, 38, 54, 0.25) 0%, rgba(227, 38, 54, 0.05) 50%, transparent 75%)',
          willChange: 'transform, opacity',
        }}
      />
      {/* Central crisp crimson micro-point */}
      <div
        ref={dotRef}
        className="absolute top-0 left-0 w-2.5 h-2.5 rounded-full"
        style={{
          backgroundColor: '#e32636',
          boxShadow: '0 0 8px 2px rgba(227, 38, 54, 0.65)',
          willChange: 'transform, opacity',
        }}
      />
    </div>
  );
};

