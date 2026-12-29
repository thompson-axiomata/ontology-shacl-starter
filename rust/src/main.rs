// Thompson Axiomata LLC — Brent Alexander Thompson
// Check action requests against the ontology with an embedded Oxigraph store.
// Run from the repository root: cargo run --manifest-path rust/Cargo.toml -- examples/*.ttl
use oxigraph::{io::RdfFormat, model::Term, sparql::{QueryResults, SparqlEvaluator}, store::Store};
use std::{env, error::Error, fs};

fn load(files: &[&str]) -> Result<Store, Box<dyn Error>> {
    let store = Store::new()?;
    for file in files {
        store.load_from_reader(RdfFormat::Turtle, fs::File::open(file)?)?;
    }
    Ok(store)
}

fn rows(store: &Store, query: &str) -> Result<Vec<String>, Box<dyn Error>> {
    let query = SparqlEvaluator::new().parse_query(&fs::read_to_string(query)?)?;
    let QueryResults::Solutions(solutions) = query.on_store(store).execute()? else {
        return Err("expected a SELECT query".into());
    };
    let mut out = Vec::new();
    for solution in solutions {
        let solution = solution?;
        let cells: Vec<_> = solution.iter().map(|(_, term)| match term {
            Term::Literal(text) => text.value().to_owned(),
            other => other.to_string(),
        }).collect();
        out.push(cells.join("  "));
    }
    Ok(out)
}

fn main() -> Result<(), Box<dyn Error>> {
    println!("Registered assets:");
    for row in rows(&load(&["ontology/core.ttl"])?, "queries/assets.rq")? {
        println!("  {row}");
    }
    for file in env::args().skip(1) {
        // Each request gets its own store, so a rejected one never reaches your graph.
        let mut messages = rows(&load(&[&file])?, "queries/proposal.rq")?;
        if messages.is_empty() {
            messages = rows(&load(&["ontology/core.ttl", &file])?, "queries/gate.rq")?;
        }
        println!("{file}: {}", if messages.is_empty() { "ACCEPTED" } else { "QUARANTINED" });
        for message in messages {
            println!("  - {message}");
        }
    }
    Ok(())
}
