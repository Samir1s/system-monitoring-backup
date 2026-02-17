"use client";

import { motion } from "framer-motion";
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

export const BentoGrid = ({
    className,
    children,
}: {
    className?: string;
    children: React.ReactNode;
}) => {
    return (
        <div
            className={cn(
                "grid md:auto-rows-[12rem] grid-cols-1 md:grid-cols-3 gap-2 max-w-7xl mx-auto ",
                className
            )}
        >
            {children}
        </div>
    );
};

export const BentoGridItem = ({
    className,
    title,
    description,
    header,
    icon,
}: {
    className?: string;
    title?: string | React.ReactNode;
    description?: string | React.ReactNode;
    header?: React.ReactNode;
    icon?: React.ReactNode;
}) => {
    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, ease: "easeOut" }}
            className={cn(
                "glass-panel rounded-xl row-span-1 group/bento transition duration-500 flex flex-col justify-between relative overflow-hidden hover:shadow-[0_0_30px_rgba(245,158,11,0.1)] hover:border-amber-500/40",
                className
            )}
        >
            <div className="flex-1 p-0 relative z-10 flex flex-col h-full min-h-0">
                {header}
            </div>

            <div className="border-t border-white/5 bg-black/40 backdrop-blur-md p-4 flex items-center gap-3 relative z-10">
                <div className="p-2 rounded-lg bg-white/5 ring-1 ring-white/10 group-hover/bento:text-amber-500 transition-colors duration-300 group-hover/bento:ring-amber-500/50">
                    {icon}
                </div>
                <div className="flex flex-col">
                    <div className="font-sans font-bold text-gray-100 text-sm tracking-tight uppercase group-hover/bento:text-amber-100 transition-colors">
                        {title}
                    </div>
                    <div className="font-mono text-zinc-500 text-[10px] tracking-wide group-hover/bento:text-zinc-400 transition-colors">
                        {description}
                    </div>
                </div>
            </div>

            {/* Subtle Gradient Overlay on Hover - Enhanced */}
            <div className="absolute inset-0 bg-gradient-to-t from-amber-500/10 via-transparent to-transparent opacity-0 group-hover/bento:opacity-100 transition-opacity duration-500 pointer-events-none" />

            {/* Cinematic Shine Effect */}
            <div className="absolute -inset-[100%] top-0 block h-[200%] w-[50%] -skew-x-12 bg-gradient-to-r from-transparent to-white opacity-0 group-hover/bento:animate-shine pointer-events-none" />
        </motion.div>
    );
};
