"use client";

import { useEffect, useState } from "react";

export function RiskGauge({ score }: { score: number }) {
    const [offset, setOffset] = useState(0);
    const radius = 80;
    const circumference = 2 * Math.PI * radius;

    // Semi-circle (50% of circumference)
    const arcLength = circumference / 2;

    useEffect(() => {
        const progress = score / 100;
        const dashOffset = arcLength * (1 - progress);
        setOffset(dashOffset);
    }, [score, arcLength]);

    const getColor = (s: number) => {
        if (s < 30) return "#10b981"; // Emerald
        if (s < 70) return "#f59e0b"; // Amber
        return "#ef4444"; // Red
    };

    return (
        <div className="flex flex-col items-center justify-center p-2 relative">
            {/* Gauge SVG - Scaled Down */}
            <svg width="140" height="84" viewBox="0 0 200 120" className="overflow-visible z-10">
                {/* Background Arc */}
                <path
                    d="M 20 100 A 80 80 0 0 1 180 100"
                    fill="none"
                    stroke="#27272a"
                    strokeWidth="10"
                    strokeLinecap="butt"
                />

                {/* Progress Arc */}
                <path
                    d="M 20 100 A 80 80 0 0 1 180 100"
                    fill="none"
                    stroke={getColor(score)}
                    strokeWidth="10"
                    strokeLinecap="butt"
                    strokeDasharray={`${arcLength} ${circumference}`}
                    strokeDashoffset={offset}
                    className="transition-[stroke-dashoffset] duration-1000 ease-out"
                />
            </svg>

            {/* Readout - Positioned absolutely to sit inside the arc */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-[10%] flex flex-col items-center z-20">
                <span className="text-3xl font-bold font-mono tracking-tighter text-zinc-100">
                    {score}
                </span>
                <span className="text-[9px] text-zinc-500 uppercase tracking-widest mt-0.5">RISK INDEX</span>
            </div>
        </div>
    );
}
