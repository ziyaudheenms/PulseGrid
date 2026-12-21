import * as TablerIcons from "@tabler/icons-react"
import type { IconProps } from "@tabler/icons-react"
import type { ComponentType } from "react"

const iconExports = TablerIcons as unknown as Record<string, ComponentType<IconProps>>

function normalize(value: string) {
  return value.replace(/^Icon/i, "").replace(/[^a-zA-Z0-9]/g, "").toLowerCase()
}

export function getTablerIcon(iconName: string): ComponentType<IconProps> {
  const cleanedName = iconName.trim()
  const aliases = [cleanedName]

  if (/^(person.?walking|walking)$/i.test(cleanedName)) aliases.push("Walk")
  if (/^laptop$/i.test(cleanedName)) aliases.push("DeviceLaptop")

  for (const alias of aliases) {
    const target = normalize(alias)
    const exact = Object.keys(iconExports).find(
      (key) => key.startsWith("Icon") && normalize(key) === target,
    )
    if (exact) return iconExports[exact]

    const suffixMatches = Object.keys(iconExports).filter(
      (key) => key.startsWith("Icon") && normalize(key).endsWith(target),
    )
    const preferred = suffixMatches.find((key) => normalize(key) === `device${target}`)
      || suffixMatches.find((key) => normalize(key) === target)
      || suffixMatches[0]
    if (preferred) return iconExports[preferred]
  }

  return iconExports.IconWorld || iconExports.IconGlobe || iconExports.IconMoodSmile
}
