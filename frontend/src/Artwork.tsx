const repeat = (n: number) => Array.from({ length: n }, (_, i) => i);
const palette = [
  ["#e3defe", "#7561dc", "#5040bc"],
  ["#d5eee9", "#38a191", "#23776c"],
  ["#ffe7d6", "#f48654", "#cf602e"],
  ["#dceafe", "#5790e8", "#3161b6"],
  ["#f8deeb", "#d9689c", "#af4076"],
  ["#faf0ca", "#d4a42e", "#ae7b18"],
];

export function Artwork({ index }: { index: number }) {
  const [paper, ink, dark] = palette[index % palette.length];
  const type = index % 9;
  return (
    <svg
      aria-hidden="true"
      className="art"
      viewBox="0 0 360 128"
      preserveAspectRatio="xMidYMid slice"
      style={{ background: paper }}
      fill="none"
      stroke={ink}
    >
      <g opacity=".25" stroke="none" fill={ink}>
        {repeat(280).map((i) => (
          <circle
            key={i}
            cx={(i % 28) * 14}
            cy={Math.floor(i / 28) * 14}
            r="0.85"
          />
        ))}
      </g>
      {type === 0 || type === 6 ? (
        <g>
          {repeat(30).map((i) => (
            <path
              key={i}
              strokeWidth={i % 5 === 0 ? 1.7 : 0.85}
              d={`M-20 ${102 - i * 1.7} C70 ${200 - i * 5},116 ${-52 + i * 6},198 ${50 + i * 1.5} S300 ${115 - i * 6},400 ${-23 + i * 4}`}
              transform={type === 6 ? "translate(360) scale(-1 1)" : ""}
            />
          ))}
          {[
            [96, 79],
            [181, 44],
            [247, 86],
            [305, 30],
          ].map(([x, y]) => (
            <circle
              key={x}
              cx={x}
              cy={y}
              r="4.5"
              fill="white"
              stroke={dark}
              strokeWidth="2"
            />
          ))}
        </g>
      ) : type === 1 ? (
        <g transform="translate(190 68)">
          {repeat(12).map((i) => (
            <path
              key={i}
              d={`M${-240 + i * 19} 100L${160 + i * 19} -100M${240 - i * 19} 100L${-160 - i * 19} -100`}
              opacity=".23"
            />
          ))}
          {[25, 4, -17].map((y, i) => (
            <g
              key={y}
              transform={`translate(0 ${y})`}
              strokeWidth="1.7"
              stroke={dark}
            >
              <path d="M-72 0L0 -34L72 0V7L0 41L-72 7Z" fill={ink} />
              <path
                d="M-72 0L0 -34L72 0L0 34Z"
                fill={i === 2 ? "#95d8c6" : paper}
              />
              <path d="M-42 0L0 -20L42 0L0 20Z" fill={i === 2 ? ink : "none"} />
              {repeat(8).map((j) => (
                <path key={j} d={`M${-61 + j * 7} ${12 + j * 3.3}v-6`} />
              ))}
            </g>
          ))}
        </g>
      ) : type === 2 || type === 7 ? (
        <g transform="translate(24 -2)">
          {[
            [2, 101, 70, 65],
            [70, 65, 119, 110],
            [70, 65, 146, 25],
            [146, 25, 218, 60],
            [119, 110, 218, 60],
            [218, 60, 282, 15],
            [218, 60, 291, 110],
            [291, 110, 348, 57],
            [70, 65, 28, 0],
            [146, 25, 160, 142],
            [282, 15, 348, 57],
            [291, 110, 218, 127],
            [119, 110, 146, 25],
          ].map(([x, y, a, b], i) => (
            <path key={i} d={`M${x} ${y}L${a} ${b}`} strokeWidth="2" />
          ))}
          {[
            [2, 101],
            [70, 65],
            [119, 110],
            [146, 25],
            [218, 60],
            [282, 15],
            [291, 110],
            [348, 57],
          ].map(([x, y], i) => (
            <g key={i}>
              <circle
                cx={x}
                cy={y}
                r={i % 3 === 1 ? 17 : 10}
                fill={i % 3 === 1 ? ink : paper}
                stroke={dark}
                strokeWidth="2"
              />
              <circle cx={x} cy={y} r="4" fill={i % 3 === 1 ? paper : ink} />
            </g>
          ))}
        </g>
      ) : type === 3 ? (
        <g>
          {repeat(13).map((i) => (
            <ellipse
              key={i}
              cx="197"
              cy={24 + i * 7}
              rx={76 + i * 2}
              ry="22"
              strokeWidth="1.6"
              fill={i % 4 === 0 ? paper : "none"}
            />
          ))}
          {repeat(6).map((i) => (
            <ellipse key={i} cx="197" cy="24" rx={12 * i + 10} ry={3 * i + 3} />
          ))}
        </g>
      ) : type === 4 || type === 8 ? (
        <g transform="translate(180 86) rotate(-28) skewX(22)">
          {repeat(40).map((i) => (
            <rect
              key={i}
              x={(i % 8) * 38 - 156}
              y={Math.floor(i / 8) * 40 - 100}
              width="31"
              height="32"
              rx="4"
              strokeWidth="1.4"
              fill={i % 5 === 0 ? ink : paper}
            />
          ))}
        </g>
      ) : (
        <g>
          {repeat(25).map((i) => (
            <path
              key={i}
              d={`M-5 110 Q${145 + i} 123 ${155 + i * 2} 50 T${227 + i * 2} 52 T400 104`}
              strokeWidth="1.25"
              transform={`translate(${i - 30},${i * 0.7})`}
            />
          ))}
        </g>
      )}
    </svg>
  );
}
