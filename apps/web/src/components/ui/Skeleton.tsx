export function Skeleton({ lines = 3 }: { lines?: number }) {
  return (
    <div className="flex flex-col gap-2 py-2">
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className="skeleton h-3 rounded-sm"
          style={{ width: `${85 - i * 12}%` }}
        />
      ))}
    </div>
  );
}
