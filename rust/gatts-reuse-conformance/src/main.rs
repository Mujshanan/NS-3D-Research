use serde_json::Value;

const FIXTURES: &str = include_str!(
    "../../../formalization/GATTS-CMI/conformance/reuse_identity_vectors.json"
);

fn first_changed(recorded: &[Value], current: &[Value]) -> Option<usize> {
    let common = recorded.len().min(current.len());
    for index in 0..common {
        if recorded[index] != current[index] {
            return Some(index);
        }
    }
    if recorded.len() != current.len() {
        return Some(common);
    }
    None
}

fn main() {
    let data: Value = serde_json::from_str(FIXTURES)
        .expect("shared reuse identity fixture JSON must parse");
    assert_eq!(
        data["schema_version"].as_str(),
        Some("gatts-reuse-conformance-v1")
    );
    let vectors = data["vectors"]
        .as_array()
        .expect("vectors must be an array");
    assert!(!vectors.is_empty());

    for vector in vectors {
        let id = vector["id"].as_str().expect("vector id");
        let recorded = vector["recorded"].as_array().expect("recorded array");
        let current = vector["current"].as_array().expect("current array");
        let changed = first_changed(recorded, current);
        let release = recorded == current;

        let expected_changed = if vector["expected_first_changed_index"].is_null() {
            None
        } else {
            Some(
                vector["expected_first_changed_index"]
                    .as_u64()
                    .expect("expected index") as usize,
            )
        };
        let expected_reverify = if vector["expected_reverification_from"].is_null() {
            None
        } else {
            Some(
                vector["expected_reverification_from"]
                    .as_u64()
                    .expect("expected re-verification index") as usize,
            )
        };

        assert_eq!(changed, expected_changed, "{id}: first changed index");
        assert_eq!(
            release,
            vector["expected_release"].as_bool().expect("release bool"),
            "{id}: release decision"
        );
        assert_eq!(changed, expected_reverify, "{id}: re-verification boundary");
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn shared_vectors_pass() {
        super::main();
    }
}
