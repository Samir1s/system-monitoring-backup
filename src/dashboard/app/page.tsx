"use client";

import { useEffect, useState, useRef } from "react";
import { RiskGauge } from "@/components/risk-gauge";
import { LiveFeed } from "@/components/live-feed";
import { AttackChart } from "@/components/attack-chart";
import { FlowData } from "@/types";
import { BentoGrid, BentoGridItem } from "@/components/ui/bento-grid";
import { ShieldAlert, Activity, Cpu, Server, Lock, Terminal } from "lucide-react";
import { motion } from "framer-motion";
import { SystemMonitor } from "@/components/system-monitor";

export default function Dashboard() {
  const [isConnected, setIsConnected] = useState(false);
  const [logs, setLogs] = useState<FlowData[]>([]);
  const [sysStats, setSysStats] = useState(null);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch("http://localhost:8000/system-stats");
        const data = await res.json();
        setSysStats(data);
      } catch (e) {
        console.error("Failed to fetch system stats", e);
      }
    };
    fetchStats();
    const interval = setInterval(fetchStats, 2000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const connect = () => {
      const ws = new WebSocket("ws://localhost:8000/ws");
      wsRef.current = ws;

      ws.onopen = () => setIsConnected(true);
      ws.onclose = () => {
        setIsConnected(false);
        setTimeout(connect, 3000);
      };
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        setLogs((prev) => [...prev.slice(-100), data]);
      };
    };

    connect();
    return () => wsRef.current?.close();
  }, []);

  const currentRisk = logs.length > 0 ? logs[logs.length - 1].risk_score : 0;
  const attackCount = logs.filter(l => l.is_attack).length;

  return (
    <main className="h-screen w-full flex flex-col relative overflow-hidden">

      {/* Floating Glass Header */}
      <header className="z-50 px-6 py-4">
        <div className="glass-panel rounded-full px-6 h-16 flex justify-between items-center mx-auto max-w-7xl animate-float">
          <div className="flex items-center gap-4">
            <div className="w-1 h-8 bg-amber-500 shadow-[0_0_10px_rgba(245,158,11,0.5)]" />
            <div className="flex flex-col justify-center">
              <h1 className="text-xl font-bold tracking-tight text-white uppercase leading-none">
                Sentinel <span className="text-zinc-500 mx-2">///</span>
              </h1>
              <span className="text-amber-500/80 text-[10px] tracking-[0.2em] font-mono mt-1">TACTICAL DEFENSE PROTOCOL</span>
            </div>
          </div>

          <div className="flex items-center gap-6 text-[10px] font-mono tracking-wider">
            <span className="text-zinc-500 uppercase hidden md:block">System Version: <span className="text-zinc-300">2.4.0</span></span>

            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full border ${isConnected ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-400" : "bg-red-500/10 border-red-500/20 text-red-400"}`}>
              <div className={`w-1.5 h-1.5 rounded-full ${isConnected ? "bg-emerald-400 animate-pulse" : "bg-red-400"}`}></div>
              {isConnected ? "ONLINE" : "OFFLINE"}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content Area - Scrollable */}
      <div className="flex-1 p-6 pt-2 overflow-y-auto flex flex-col items-center">
        <BentoGrid className="max-w-7xl w-full pb-6">
          {/* Top: Feature Graph (Hero - Full Width & Taller) */}
          <BentoGridItem
            className="md:col-span-3 md:row-span-2"
            title=""
            description=""
            header={<AttackChart data={logs} />}
            icon={null}
          />

          {/* Middle Row: Stats & Vitals */}
          <BentoGridItem
            className="md:col-span-1"
            title="Threat Level"
            description="ENSEMBLE RISK SCORING"
            header={<div className="h-full flex items-center justify-center relative"><RiskGauge score={currentRisk} /></div>}
            icon={<ShieldAlert className="h-4 w-4 text-amber-500" />}
          />

          <BentoGridItem
            className="md:col-span-1"
            title="Interceptions"
            description="TOTAL BLOCKED THREATS"
            header={
              <div className="flex items-center justify-center h-full relative">
                <div className="absolute inset-0 bg-amber-500/5 blur-2xl rounded-full" />
                <span className="text-5xl font-bold text-white font-mono tracking-tighter tabular-nums drop-shadow-[0_0_10px_rgba(255,255,255,0.2)]">
                  {attackCount}
                </span>
              </div>
            }
            icon={<Lock className="h-4 w-4 text-zinc-500" />}
          />

          <BentoGridItem
            className="md:col-span-1"
            title="System Telemetry"
            description="HOST PERFORMANCE METRICS"
            header={<SystemMonitor stats={sysStats} />}
            icon={<Cpu className="h-4 w-4 text-zinc-500" />}
          />

          {/* Bottom: Logs */}
          <BentoGridItem
            className="md:col-span-3"
            title="Network Traffic Stream"
            description="REAL-TIME PACKET INSPECTION"
            header={<LiveFeed logs={logs} />}
            icon={<Terminal className="h-4 w-4 text-emerald-500" />}
          />
        </BentoGrid>
      </div>
    </main>
  );
}
