export function Background() {
  const points = [[360,50],[40,180],[170,230],[230,360]]
  return (
    <div aria-hidden className="fixed inset-0 -z-10 pointer-events-none flex items-center justify-center">
      <svg viewBox="0 0 400 400" className="w-[70vmin] h-[70vmin] opacity-25">
        <path d="M360 50 L40 180 L170 230 L230 360 Z M360 50 L170 230"
          fill="none" stroke="white" strokeWidth="4"
          strokeLinecap="round" strokeLinejoin="round" strokeDasharray="0 14" />
        {points.map(([x, y]) => <circle key={`${x}-${y}`} cx={x} cy={y} r="7" fill="white" />)}
      </svg>
    </div>
  )
}
