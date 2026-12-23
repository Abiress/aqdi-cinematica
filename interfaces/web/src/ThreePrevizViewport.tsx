import React, { useEffect, useRef, useState } from "react";
import * as THREE from "three";

export default function ThreePrevizViewport() {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const [playing, setPlaying] = useState(true);
  const playingRef = useRef(true);

  useEffect(() => {
    playingRef.current = playing;
  }, [playing]);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth || 720;
    const height = 360;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x09090b);

    const camera = new THREE.PerspectiveCamera(35, width / height, 0.1, 100);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    container.innerHTML = "";
    container.appendChild(renderer.domElement);

    scene.add(new THREE.GridHelper(16, 16, 0x52525b, 0x27272a));
    scene.add(new THREE.AmbientLight(0x404060, 1.2));
    const key = new THREE.DirectionalLight(0xfff4e0, 2.2);
    key.position.set(5, 8, 5);
    scene.add(key);

    const lead = new THREE.Mesh(
      new THREE.CapsuleGeometry(0.35, 1.1, 4, 8),
      new THREE.MeshStandardMaterial({ color: 0xf59e0b })
    );
    lead.position.set(0, 0.9, 0);
    scene.add(lead);

    const coLead = new THREE.Mesh(
      new THREE.CapsuleGeometry(0.35, 1.1, 4, 8),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8 })
    );
    coLead.position.set(-2, 0.9, -1.5);
    scene.add(coLead);

    let animId = 0;
    let t = 0;
    const animate = () => {
      animId = requestAnimationFrame(animate);
      if (playingRef.current) {
        t += 0.015;
      }
      camera.position.set(Math.sin(t) * 6, 2.4, Math.cos(t) * 6);
      camera.lookAt(0, 1, 0);
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(animId);
      renderer.dispose();
    };
  }, []);

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-amber-400">
          Offline Three.js 3D Previz Viewport (Zero AI Required)
        </span>
        <button
          onClick={() => setPlaying(!playing)}
          className="rounded border border-zinc-700 px-3 py-1 text-xs hover:border-amber-500"
        >
          {playing ? "Pause Camera" : "Play Camera"}
        </button>
      </div>
      <div ref={mountRef} className="w-full overflow-hidden rounded border border-zinc-800" />
    </div>
  );
}
