interface Props {
  size?: number
  animated?: boolean
}

export default function Mascot({ size = 80, animated = true }: Props) {
  return (
    <div
      className={`inline-block ${animated ? 'animate-float' : ''}`}
      style={{ width: size, height: size }}
    >
      <img
        src="/mascot.jpg"
        alt="杏林乐语 - 五音疗愈吉祥物"
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'contain',
          display: 'block'
        }}
        draggable={false}
      />
    </div>
  )
}
