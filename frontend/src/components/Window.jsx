export default function Window({ title, children }) {
  return (
    <div className="app-window w-full max-w-[390px] mx-auto bg-[#bfbfbf] rounded-t-2xl shadow-2xl flex flex-col min-h-dvh">
      <div className="window-header px-4 py-2.5 flex justify-between items-center w-full">
        <span className="text-white text-sm font-medium tracking-wide">{title}</span>
        <div className="flex gap-1.5">
          <button type="button" aria-label="Minimize" className="w-5 h-5 retro-bevel-outset"></button>
          <button type="button" aria-label="Maximize" className="w-5 h-5 retro-bevel-outset"></button>
        </div>
      </div>
      <div className="p-5 flex-1 flex flex-col min-h-0">{children}</div>
    </div>
  )
}
