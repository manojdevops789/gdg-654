import { getServerSession } from "next-auth/next";
import { authOptions } from "../api/auth/[...nextauth]/route";
import { redirect } from "next/navigation";

export default async function Dashboard() {
    const session = await getServerSession(authOptions);

    if (!session) {
        redirect("/auth/signin");
    }

    return (
        <div className="min-h-screen bg-black text-white font-sans selection:bg-purple-500 selection:text-white">
            {/* Background */}
            <div className="fixed inset-0 bg-[linear-gradient(to_right,#80808012_1px,transparent_1px),linear-gradient(to_bottom,#80808012_1px,transparent_1px)] bg-[size:24px_24px] pointer-events-none -z-20" />

            {/* Navbar */}
            <nav className="border-b border-white/10 bg-black/50 backdrop-blur-md sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
                    <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-600">
                        Stock Aura <span className="text-xs font-mono text-gray-500 ml-2">PRO</span>
                    </span>
                    <div className="flex items-center gap-4">
                        <span className="text-sm text-gray-400">Welcome, {session.user?.name}</span>
                        <div className="w-8 h-8 rounded-full bg-gradient-to-r from-blue-500 to-purple-500 flex items-center justify-center font-bold">
                            {session.user?.name?.[0].toUpperCase()}
                        </div>
                    </div>
                </div>
            </nav>

            <main className="max-w-7xl mx-auto px-6 py-10 space-y-12">

                {/* Status Hero */}
                <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-gray-900 to-black border border-white/10 p-10">
                    <div className="absolute top-0 right-0 w-64 h-64 bg-green-500/10 rounded-full blur-[80px]" />

                    <div className="relative z-10 flex flex-col md:flex-row justify-between items-center gap-8">
                        <div>
                            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-green-500/10 border border-green-500/20 mb-4">
                                <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                                <span className="text-xs font-bold text-green-400">SYSTEM OPERATIONAL</span>
                            </div>
                            <h1 className="text-4xl font-bold mb-4">Your Investment Command Center</h1>
                            <p className="text-gray-400 max-w-xl">
                                You have full access to the High-Precision forecasting engine.
                                Download the desktop client to start analyzing the market in real-time.
                            </p>
                            <div className="mt-8 flex gap-4">
                                <a href="/download" className="px-6 py-3 bg-white text-black font-bold rounded-lg hover:scale-105 transition">
                                    Get Desktop App
                                </a>
                                <button className="px-6 py-3 bg-white/10 border border-white/10 rounded-lg hover:bg-white/20 transition">
                                    View Documentation
                                </button>
                            </div>
                        </div>

                        {/* Mini Stat Card */}
                        <div className="bg-white/5 backdrop-blur-md border border-white/10 p-6 rounded-2xl w-full max-w-sm">
                            <h3 className="text-gray-400 text-sm mb-4">RECENT SIGNAL ACCURACY</h3>
                            <div className="flex items-end gap-2 mb-2">
                                <span className="text-5xl font-bold text-white">94.2%</span>
                                <span className="text-green-400 mb-2">▲ 2.1%</span>
                            </div>
                            <div className="w-full h-1 bg-white/10 rounded-full overflow-hidden">
                                <div className="h-full bg-gradient-to-r from-blue-500 to-purple-500 w-[94%]" />
                            </div>
                            <p className="text-xs text-gray-500 mt-4">Based on last 50 verified predictions via Stock Aura Agent.</p>
                        </div>
                    </div>
                </section>

                {/* Step by Step Guide */}
                <section>
                    <h2 className="text-2xl font-bold mb-8 flex items-center gap-3">
                        <span className="w-1 h-8 bg-purple-500 rounded-full" />
                        Mastering the Agent
                    </h2>
                    <div className="grid md:grid-cols-3 gap-6">
                        <GuideCard
                            step="01"
                            title="Install & Sync"
                            desc="Install the Windows application. Log in with your dashboard credentials to sync your cloud history."
                        />
                        <GuideCard
                            step="02"
                            title="Ask or Show"
                            desc="Type 'Analyze AAPL' or take a screenshot of your TradingView chart. The agent sees what you see."
                        />
                        <GuideCard
                            step="03"
                            title="Execute with Confidence"
                            desc="Look for the Confidence Score. If it's >90%, the Multi-Factor model has identified a high-probability setup."
                        />
                    </div>
                </section>

                {/* Advantages */}
                <section className="grid md:grid-cols-2 gap-8">
                    <div className="p-8 rounded-2xl bg-[#0a0a0a] border border-white/10 hover:border-blue-500/30 transition group">
                        <div className="w-12 h-12 bg-blue-500/10 rounded-xl flex items-center justify-center mb-6 text-blue-400 group-hover:scale-110 transition">
                            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
                        </div>
                        <h3 className="text-xl font-bold mb-2">Multi-Factor Analysis</h3>
                        <p className="text-gray-400 leading-relaxed">
                            Most bots only look at price. Stock Aura correlates <strong>RSI, MACD, Volume, and Trend</strong> simultaneously using a custom LSTM Neural Network.
                        </p>
                    </div>

                    <div className="p-8 rounded-2xl bg-[#0a0a0a] border border-white/10 hover:border-purple-500/30 transition group">
                        <div className="w-12 h-12 bg-purple-500/10 rounded-xl flex items-center justify-center mb-6 text-purple-400 group-hover:scale-110 transition">
                            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                        </div>
                        <h3 className="text-xl font-bold mb-2">Confidence Scoring</h3>
                        <p className="text-gray-400 leading-relaxed">
                            The agent calculates a strictly mathematical confidence score. It filters out noise and only alerts you when statistical probability is on your side.
                        </p>
                    </div>
                </section>
            </main>
        </div>
    );
}

function GuideCard({ step, title, desc }: { step: string, title: string, desc: string }) {
    return (
        <div className="bg-white/5 border border-white/10 p-6 rounded-xl hover:bg-white/10 transition">
            <div className="text-4xl font-bold text-white/10 mb-4">{step}</div>
            <h3 className="text-lg font-bold mb-2">{title}</h3>
            <p className="text-sm text-gray-400 leading-relaxed">{desc}</p>
        </div>
    )
}
