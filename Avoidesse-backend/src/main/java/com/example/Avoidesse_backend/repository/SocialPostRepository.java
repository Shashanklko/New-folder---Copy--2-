package com.example.Avoidesse_backend.repository;

import com.example.Avoidesse_backend.model.SocialPost;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface SocialPostRepository extends JpaRepository<SocialPost, Integer> {

    List<SocialPost> findByDistrict(String district);
}


