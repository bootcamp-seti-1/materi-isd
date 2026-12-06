import MenuItem from "./MenuItem.jsx";

export default function MenuList({ menus, sedangPesan, onPesan }) {
  return (
    <ul style={{ listStyle: "none", padding: 0 }}>
      {menus.map((m) => (
        <MenuItem
          key={m.id}
          menu={m}
          disabled={!!sedangPesan[m.id]}
          onPesan={onPesan}
        />
      ))}
    </ul>
  );
}