export default function SectionCard({ title, children, action }) {
  return (
    <section className="card-section">
      <div className="card-header">
        <h2>{title}</h2>
        {action}
      </div>
      <div className="card-body">{children}</div>
    </section>
  );
}
