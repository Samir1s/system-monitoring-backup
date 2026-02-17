"use client";

import { FlowData } from "@/types";
import { useEffect, useRef } from "react";

export function LiveFeed({ logs }: { logs: FlowData[] }) {
    const bottomRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [logs]);

    return (
        <div className="flex flex-col h-full bg-[#050505] font-mono text-[10px] overflow-hidden relative">
            <div className="absolute inset-0 pointer-events-none bg-scanline z-10 opacity-20" />

            <div className="flex-1 overflow-y-auto p-2 space-y-1 scrollbar-none">
                {logs.length === 0 && <div className="text-zinc-600 animate-pulse">&gt; AWAITING PACKET STREAM...</div>}

                {logs.map((log, i) => {
                    if (typeof log.risk_score === 'undefined') return null;

                    return (
                        <div key={i} className="flex gap-2 items-start opacity-80 hover:opacity-100 transition-opacity">
                            <span className="text-zinc-600 select-none">{(i + 1).toString().padStart(4, '0')}</span>

                            <div className="flex-1 break-all">
                                <span className="text-zinc-500 mr-2">[{new Date().toLocaleTimeString()}]</span>
                                <span className={log.is_attack ? "text-red-500 font-bold" : "text-emerald-500"}>
                                    {log.is_attack ? "ALERT" : "INFO"}
                                </span>
                                <span className="text-zinc-400 mx-2">
                                    {log.features && (log.features as any).src_ip ? (log.features as any).src_ip : "UNKNOWN_SRC"}
                                    {" -> "}
                                    {log.features && (log.features as any).dst_ip ? (log.features as any).dst_ip : "UNKNOWN_DST"}
                                </span>
                                <span className="text-zinc-600">
                                    RISK: {log.risk_score.toFixed(2)}
                                </span>
                                {log.is_attack === 1 && log.explanation && (
                                    <div className="ml-4 text-red-400/70 border-l border-red-900/50 pl-2 mt-0.5">
                                        &gt; ANALYSIS: {log.explanation}
                                    </div>
                                )}
                            </div>
                        </div>
                    )
                })}
                <div ref={bottomRef} />
            </div>

            {/* Input Line Simulation */}
            <div className="bg-[#0c0c0e] p-1 text-zinc-500 border-t border-zinc-800 flex items-center">
                <span className="mr-2 animate-pulse text-amber-500">_</span>
                <span>LISTENING ON PORT 8080</span>
            </div>
        </div>
    );
}
