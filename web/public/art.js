// Repeated details share a single filled path.
function artRow(n, draw) {
  return Array.from({length:n}, (_, i) => draw(i)).join('')
}

function artTower(x, y, body, cut) {
  return [
    [body, `M${x} ${y}l1 4c0 2 5 3 4 8l-1 2h2v2l-2 2v11h2v2l-2 2v12h3v2l-2 3v14h2v3l-2 2v${31-y}h-10v-${31-y}l-2-2v-3h2v-14l-2-3v-2h3v-12l-2-2v-2h2v-11l-2-2v-2h2l-1-2c-1-5 4-6 4-8Z`],
    [cut, [14,29,45,64].map((v,i)=>`M${x-(i<2?5:6)} ${y+v}h${i<2?10:12}v1h-${i<2?10:12}Z`).join('') +
      `M${x-3.5} ${y+11}q-.2-3 3.5-5q-2.2 2.6-2 5Z
       M${x-3} ${y+36}h6v1h-6ZM${x-3} ${y+40}h6v1h-6Z
       M${x-3} ${y+51}h6v1h-6ZM${x-3} ${y+61}h6v1h-6Z`+
      artRow(3,i=>`M${x-3+i*2.4} ${y+27}v-5q0-2 .7-2.5q.7.5.7 2.5v5Z`)]
  ]
}

// Quadratic midrib with swept, tapering leaflets.
function artFrond(side, cx, cy, x, y) {
  function point(t,dx=0,dy=0) {
    let u=1-t
    return [32+side*(2*t*u*cx+t*t*x+dx),18*u*u+2*t*u*cy+t*t*y+dy]
      .map(n=>+n.toFixed(2)).join(' ')
  }
  return `M32 18Q${32+side*cx} ${cy-2} ${32+side*x} ${y}Q${32+side*cx} ${cy+2} 32 20Z`+
    artRow(13,i=>{
      let t=i/15, d=1+7*Math.sin(t*3.45), a=y>30 ? -2-3*Math.sin(t*3.45) : 2-5*t
      return `M${point(t+.115)}Q${point(t+.1,a*.5,d*.35)} ${point(t+.14,a,d)}Q${point(t,a*.3,d*.35)} ${point(t)}Z`
    })
}

const ART = {
  chai: {w:64,h:100,parts:[
    ['ink','M29 30C39 20 17 14 34 0C26 14 47 17 29 30M17 29C24 22 9 18 22 9C17 18 30 21 17 29M43 28C51 21 38 20 49 12C46 18 57 21 43 28'],
    ['ink','M0 37C0 29 64 29 64 37L52 96C51 101.3333 13 101.3333 12 96Z'],
    ['paper','M3 37C3 33 61 33 61 37L59 48Q32 55 5 48ZM8 57Q10 55 13 58L18 90L15 89ZM18 60Q21 57 24 60L26 92L22 91ZM29 61Q32 58 35 61L34 93H30ZM40 60Q43 57 46 60L42 91L38 92ZM51 58Q54 55 56 57L49 89L46 90Z'],
    ['deep','M4.4 45C5 39 59 39 59.6 45L59 48.2Q32 55.2 5 48.2Z']
  ]},
  person: {w:32,h:100,parts:[
    ['ink','M13 12Q12 11 11.5 9Q9 6 11 7Q9 3 10 1L12 1.5Q14 0 17 0Q23 0 21 7Q23 6 20.5 9Q20 11 19 12L19 13L20 15Q28 17 29 20L31 34L29 35L31 50Q32 54 29 57L28 56L28 53L27 54L26 51L24 29L23 45L25 56L24 75L26 95Q32 98 30 100H20L16 59L12 78L10 100H0Q0 98 5 95L6 73L7 50L8 42L8.5 29L7 32L5 49L6 54L5 54L4 53L4 57Q0 58 1 50L2 34H1L4 20Q5 18 12 15L13 12Z'],
    ['red','M11 15L15.5 18L20 15L18 20L16 19L16 30L15 20L13 21ZM12 6Q14 5 15 3Q19 6 21 5L20 6Q17 6 15 5ZM18 26H23L22 31L20 32L18 31ZM7 49L23 47L22 49ZM6 74L11 72L7.5 74L10 76ZM21 73L24 72L24 74ZM6 94L10 93L10 94ZM20 94L25 93L25 94ZM3 32L7 31L7 32ZM25 32L30 33L25 33Z']
  ]},
  elephant: {w:153,h:100,parts:[
    ['deep','M39 48L60 60L50 88Q57 95 53 97H36L34 91L39 72ZM97 39L118 41L111 91Q118 94 116 97H98Z'],
    ['ink','M0 78C8 65 1 38 12 23C24 4 58 -1 83 9Q91 13 99 6Q105 0 111 2Q126 -5.2915 132 14Q140 19 139 34C138 53 135 87 146 77L149 71L153 73Q152 91 138 87C126 84 129 58 121 47Q112 46 109 55L101 72L100 92Q107 95 105 100H84L83 95L84 68Q64 76 42 65Q35 75 29 79L28 91Q35 94 34 100H13L12 93L16 73Q19 66 15 58Q9 49 10 36C7 54 11 71 0 78'],
    ['red','M109 16C95 4 77 14 84 34Q90 53 99 49Q89 46 87 29Q86 9 109 16M113 28Q118 21 124 27Q119 25 113 28M130 50L136 49Q133 51 130 50M131 54L136 53Q134 55 131 54M132 58L136 57Q134 59 132 58M103 22Q106 33 99 44Q109 34 103 22'],
    ['paper','M118 42Q134 48 151 33Q143 51 121 48Q118 47 118 42ZM116 28Q119 25 122 28Q119 31 116 28ZM119 27a1 1 0 1 0 0 2a1 1 0 1 0 0-2M86 98q1-5 3 0ZM90 98q2-6 4 0ZM95 98q1-5 3 0ZM15 98q1-5 3 0ZM19 98q2-6 4 0ZM24 98q1-5 3 0Z']
  ]},
  coconut: {w:64,h:100,parts:[
    ['ink','M30 17Q43 47 26 100H34Q46 44 33 17Z'],
    ['red',artRow(15,i=>{let t=i/15;return `M${32+13*t-18*t*t} ${22+76*t}q2 1 4.5 .8l-4.5 .6Z`})],
    ['ink',artFrond(1,14,-7.48683,26,5)+artFrond(-1,10,-5,24,3)+
      artFrond(-1,23,6,32,28)+artFrond(1,23,4,32,25)+
      artFrond(-1,16,20,19,41)+artFrond(1,16,19,16,38)],
    ['deep','M30 23a2.5 3 0 1 0 5 0a2.5 3 0 1 0-5 0M26 20a3 4 0 1 0 6 0a3 4 0 1 0-6 0M33 21a3 4 0 1 0 6 0a3 4 0 1 0-6 0']
  ]},
  charminar: {w:76,h:100,parts:[
    ...artTower(22,6,'deep','red'), ...artTower(54,6,'deep','red'),
    ['red','M16 55H60V100H16Z'],
    ['ink',artRow(15,i=>`M${12+i*3.5} 45v-2l1.5-2l1.5 2v2Z`)+'M11 43H65V45H11Z'],
    ['ink','M7 100V44H69V100H56V84Q56 72 38 62Q20 72 20 84V100Z'],
    ['red',artRow(11,i=>`M${13.9+i*4.5} 55v-4q0-2 1.6-3q1.6 1 1.6 3v4Z`)+'M10 57H66V59H10ZM17 99V84Q17 69 38 60Q19 72 19 84V99ZM59 99V84Q59 69 38 60Q57 72 57 84V99Z'],
    ['red','M19 64a2 2 0 1 0 4 0a2 2 0 1 0-4 0M53 64a2 2 0 1 0 4 0a2 2 0 1 0-4 0'],
    ...artTower(7,0,'ink','red'), ...artTower(69,0,'ink','red')
  ]},
  qutub: {w:22,h:100,parts:[
    ['ink','M7.5 0H14.5V1.5H14L15.5 23L18 57L22 100H0L4 57L6.5 23L8 1.5H7.5Z'],
    ['deep',artRow(7,i=>{
      let k=i-3
      return `M${10+k*2.8} 100L${10.4+k*1.9} 61${i%2?'l.6-2l.6 2':'q.6-3 1.2 0'}L${12+k*2.8} 100Z`
    })+artRow(5,i=>`M${5+i*2.7} 57l${2-i} -17l.7-1.8l.7 1.8L${6.5+i*2.7} 57Z`)+
      artRow(5,i=>`M${6+i*2.2} 36l${1-.5*i} -10q.6-2 1.2 0L${7.2+i*2.2} 36Z`)],
    ['red','M8.4 2H13.6V3H8.4ZM8 7H14V8H8ZM7.5 16H14.5V17H7.5ZM7.5 18H14.5V18.6H7.5ZM4 66H18V67H4ZM3 90H19V91H3Z'],
    ...[10,21,36,57].flatMap((y,i)=>[
      ['ink',`M${5-i} ${y}h${12+i*2}v2l-2 2h-${8+i*2}l-2-2Z`],
      ['red',`M${6-i} ${y+1}h${10+i*2}v.7h-${10+i*2}Z`+artRow(5,k=>`M${7-i+k*(1.8+i*.5)} ${y+2}l.45 1l.45-1Z`)]])
  ]},
  unity: {w:40,h:100,parts:[
    ['ink','M15 6Q15 0 20 0Q25 0 25 6Q26.8 4 25.5 9L24.5 9L24 12L32 16Q36 18 35 27L37 45L36 49L36 53L34 56L32 55L32 51L31 53L30 48L32 67L29 73L28 88L33 91V93H21L20 76L17 93H5V91L11 87L8 68L10 50L9 54L8 53L8 57L6 57L4 54L4 41L5 21Q5 16 16 12L15.5 9Q14 10 14 6ZM5 92H35V94H38V97H40V100H0V97H2V94H5Z'],
    ['deep','M16 6Q17 4.5 19 6ZM21 6Q23 4.5 24 6ZM20 6L21 9L19 9ZM17.5 10.5Q20 9.5 22 10.5ZM16 9Q18 15 23 12Q19 17 16 9ZM14 13Q17 26 30 32L29 46Q13 40 10 19ZM25 14L33 18L30 30ZM12 54L26 58L15 84Z'],
    ['red','M7 29L10 45L7 51L8 43ZM32 25L31 43L34 49L33 41ZM16 15Q19 23 25 27L21 22ZM23 15Q21 19 24 22L23 18ZM25 16L29 28L28 19ZM12 17Q16 32 29 35Q15 34 12 17M11 27Q15 38 27 41Q14 40 11 27M11 50Q21 50 28 45L27 48Q19 51 11 50ZM12 52Q24 56 29 50Q25 59 12 52ZM10 57L12 74L13 69ZM29 54Q31 68 26 78L28 62ZM22 61L17 84L17 78ZM12 56Q16 62 26 61Q14 64 12 56M12 63Q17 70 22 64L16 81Q16 70 12 63ZM26 58Q24 75 25 85L22 72ZM3 96H37V97H3Z']
  ]}
}
if (typeof module !== 'undefined') module.exports = ART;

// Each pair shows the old operation on the left and Tez on the right.
function illustrate(canvas,row){
  const g=canvas.getContext('2d')
  g.scale(2,2)
  function box(x,y,w,h,color=ink){
    g.fillStyle=color
    g.fillRect(x,y,w,h)
  }
  function letter(x,y,s,color){
    g.fillStyle=color
    g.font='bold 22px '+getComputedStyle(document.body).fontFamily
    g.fillText(s,x,y)
  }
  function paint(t){
    g.clearRect(0,0,150,74)
    box(64,36,18,3,paper)
    g.fillStyle=paper
    g.fill(new Path2D('M76 29L86 37L76 45Z'))
    if(row===0){
      box(1,6,54,62)
      for(let i=0;i<42;i++)box(4+i%6*8,9+Math.floor(i/6)*8,6,6,i===Math.floor(t*42)?red:paper)
      box(101,18,40,38)
      for(let i=0;i<4;i++){
        box(105+i*9,13,4,48)
        box(96,21+i*9,50,4)
      }
      box(105,22,32,30,paper)
      letter(112,45,'क',ink)
    }else if(row===1){
      for(const x of [3,96]){
        box(x,5,52,64)
        box(x+3,8,46,58,paper)
        for(let y=16;y<63;y+=8)box(x+9,y,34,3)
        box(x-3,12+48*(x===3?t*7%1:t),58,6,deep)
      }
    }else{
      for(let i=0;i<3;i++){
        box(i*19,22,18,30,i===Math.floor(3*t)?paper:ink)
        letter(i*19+1,45,'कमल'[i],i===Math.floor(3*t)?ink:paper)
      }
      for(let i=0;i<3;i++)box(93+i*3+t*6,27+9*i,15,3,paper)
      box(111+t*6,20,33,34,ink)
      letter(118+t*6,45,'క',paper)
    }
  }
  let frame,visible=false
  function loop(time){
    paint(reduced.matches?.38:time%2100/2100)
    if(visible && !reduced.matches)frame=requestAnimationFrame(loop)
  }
  function update(){
    cancelAnimationFrame(frame)
    loop(performance.now())
  }
  reduced.addEventListener('change',update)
  new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;update()}).observe(canvas)
}
