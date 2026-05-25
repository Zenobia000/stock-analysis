/** Tiny clsx replacement (no dep). */
export default function clsx(...args: Array<string | false | null | undefined>): string {
  return args.filter(Boolean).join(' ');
}
