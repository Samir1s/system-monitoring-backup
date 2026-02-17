"use client";

import { Activity, Cpu, HardDrive, Network } from "lucide-react";

interface SystemStats {
    cpu: {
        usage: number;
        cores: number;
    };
    memory: {
        percent: number;
        used_gb: number;
        total_gb: number;
    };
    network: {
        bytes_recv_mb: number;
        bytes_sent_mb: number;
        open_ports: number;
        active_connections?: number;
    };
}

const SegmentedBar = ({ percent, color = "bg-zinc-500" }: { percent: number; color?: string }) => {
    const segments = 20;
    const activeSegments = Math.ceil((percent / 100) * segments);

    return (
        <div className="flex gap-0.5 w-full h-1.5">
            {Array.from({ length: segments }).map((_, i) => (
                <div
                    key={i}
                    className={`flex-1 rounded-[1px] ${i < activeSegments ? color : "bg-zinc-900"}`}
                />
            ))}
        </div>
    );
};

export function SystemMonitor({ stats }: { stats: SystemStats | null }) {
    if (!stats) return <div className="text-zinc-600 text-xs font-mono text-center p-4">WAITING FOR TELEMETRY...</div>;

    return (
        <div className="flex flex-col gap-2 p-1 font-mono text-[10px] h-full justify-center">
            {/* CPU */}
            <div className="space-y-0.5">
                <div className="flex justify-between text-zinc-500 text-[9px] uppercase">
                    <span className="flex items-center gap-1"><Cpu size={8} /> CPU ({stats.cpu.cores})</span>
                    <span className={stats.cpu.usage > 80 ? "text-red-500 font-bold" : "text-zinc-300"}>{stats.cpu.usage}%</span>
                </div>
                <SegmentedBar percent={stats.cpu.usage} color={stats.cpu.usage > 80 ? "bg-red-500" : "bg-zinc-400"} />
            </div>

            {/* RAM */}
            <div className="space-y-0.5">
                <div className="flex justify-between text-zinc-500 text-[9px] uppercase">
                    <span className="flex items-center gap-1"><HardDrive size={8} /> MEMORY</span>
                    <span className="text-zinc-300">{stats.memory.used_gb}/{stats.memory.total_gb} GB</span>
                </div>
                <SegmentedBar percent={stats.memory.percent} color="bg-amber-600" />
            </div>

            {/* Network */}
            <div className="grid grid-cols-3 gap-1 mt-1">
                <div className="bg-[#0c0c0e] p-1.5 border border-zinc-800 flex flex-col items-center">
                    <span className="text-zinc-600 text-[8px] uppercase tracking-widest">PORTS</span>
                    <span className="text-zinc-200 font-bold text-sm">{stats.network.open_ports}</span>
                </div>
                <div className="bg-[#0c0c0e] p-1.5 border border-zinc-800 flex flex-col items-center">
                    <span className="text-zinc-600 text-[8px] uppercase tracking-widest">ACTIVE</span>
                    <span className="text-zinc-200 font-bold text-sm">{stats.network.active_connections ?? 0}</span>
                </div>
                <div className="bg-[#0c0c0e] p-1.5 border border-zinc-800 flex flex-col items-center">
                    <span className="text-zinc-600 text-[8px] uppercase tracking-widest">IO (MB)</span>
                    <span className="text-zinc-200 font-bold text-sm">{stats.network.bytes_recv_mb}</span>
                </div>
            </div>
        </div>
    );
}
